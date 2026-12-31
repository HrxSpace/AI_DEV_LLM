#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""packctl — Ubuntu 单用户训练工作台的依赖“能力包”管理器。

用法：
  python packs/packctl.py list
  python packs/packctl.py plan --packs core,advisor
  python packs/packctl.py status
  python packs/packctl.py install --packs core,advisor --execute --yes
  python packs/packctl.py uninstall --packs advisor --execute --yes

安全约定：
  - 不带 --execute 永远是 dry-run；plan 不写系统、不下载大依赖；
  - --execute 还必须带 --yes；仅支持 Ubuntu（非 Ubuntu 需 --force）；
  - 能力包使用独立 venv，避免 torch/CUDA 版本互相污染；
  - 外部仓库/手工步骤不会被自动执行，只登记到 marker 的 manual_steps。
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import yaml

ROOT = Path(__file__).resolve().parent
MANIFEST_DIR = ROOT / "manifests"
STATE_DIR = Path(os.environ.get("EDGE_WORKBENCH_HOME", str(Path.home() / ".edge-workbench")))
VENV_DIR = STATE_DIR / "venvs"
MARKER_DIR = STATE_DIR / "packs"
DEFAULT_PACKS = "core,advisor"


class PackError(RuntimeError):
    pass


def load_manifests() -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    if not MANIFEST_DIR.exists():
        raise PackError(f"manifest 目录不存在：{MANIFEST_DIR}")
    for p in sorted(MANIFEST_DIR.glob("*.yaml")):
        with open(p, "r", encoding="utf-8") as f:
            m = yaml.safe_load(f) or {}
        if not isinstance(m, dict) or not m.get("id"):
            raise PackError(f"manifest 缺少 id：{p}")
        m["_path"] = str(p)
        if m["id"] in out:
            raise PackError(f"manifest id 重复：{m['id']}")
        out[m["id"]] = m
    return out


def parse_packs(spec: str) -> List[str]:
    return [x.strip() for x in spec.split(",") if x.strip()]


def resolve(order: List[str], manifests: Dict[str, Dict[str, Any]]) -> List[str]:
    result: List[str] = []
    visiting: set = set()
    visited: set = set()

    def visit(pid: str) -> None:
        if pid in visited:
            return
        if pid in visiting:
            raise PackError(f"能力包依赖成环：{pid}")
        if pid not in manifests:
            raise PackError(f"未知能力包：{pid}")
        visiting.add(pid)
        for dep in manifests[pid].get("depends_on") or []:
            visit(dep)
        visiting.remove(pid)
        visited.add(pid)
        result.append(pid)

    for pid in order:
        visit(pid)
    return result


def _read_os_release() -> Dict[str, str]:
    info: Dict[str, str] = {}
    p = Path("/etc/os-release")
    if p.exists():
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                info[k.strip()] = v.strip().strip('"')
    return info


def _run_capture(cmd: List[str], timeout: int = 8) -> Optional[str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
        if r.returncode == 0:
            return r.stdout.strip()
    except Exception:
        pass
    return None


def environment() -> Dict[str, Any]:
    osr = _read_os_release()
    name = osr.get("PRETTY_NAME") or platform.platform()
    is_ubuntu = osr.get("ID", "").lower() == "ubuntu" or "ubuntu" in name.lower()
    gpu_text = _run_capture(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
    gpus: List[Dict[str, Any]] = []
    if gpu_text:
        for line in gpu_text.splitlines():
            parts = [x.strip() for x in line.split(",")]
            if len(parts) >= 2:
                try:
                    gpus.append({"name": parts[0], "vram_gb": round(float(parts[1]) / 1024, 1)})
                except ValueError:
                    gpus.append({"name": line, "vram_gb": None})
    try:
        free_gb = round(shutil.disk_usage(Path.home()).free / (1024 ** 3), 1)
    except Exception:
        free_gb = None
    py = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    cmds = {c: bool(shutil.which(c)) for c in ("python3", "git", "curl", "sudo", "apt-get", "uv", "nvidia-smi")}
    return {
        "os": name, "is_ubuntu": is_ubuntu, "kernel": platform.release(), "arch": platform.machine(),
        "python": py, "python_ok": (sys.version_info >= (3, 10) and sys.version_info < (3, 14)),
        "gpus": gpus, "nvidia_smi": bool(shutil.which("nvidia-smi")), "disk_free_gb": free_gb,
        "commands": cmds, "state_dir": str(STATE_DIR),
    }


def marker_path(pid: str) -> Path:
    return MARKER_DIR / f"{pid}.json"


def read_marker(pid: str) -> Optional[Dict[str, Any]]:
    p = marker_path(pid)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {"corrupt": True, "path": str(p)}


def venv_path(m: Dict[str, Any]) -> Optional[Path]:
    v = m.get("venv")
    return VENV_DIR / v if v else None


def venv_has_python(vp: Optional[Path]) -> bool:
    """venv 目录存在不代表可用；必须确认解释器可执行。"""
    if not vp:
        return False
    return (vp / "bin" / "python").exists() or (vp / "Scripts" / "python.exe").exists()


def module_importable(vp: Optional[Path], module: Optional[str]) -> bool:
    if not vp or not module or not venv_has_python(vp):
        return True
    probe = subprocess.run([str(vp / "bin" / "python"), "-c", f"import {module}"],
                           capture_output=True, text=True)
    return probe.returncode == 0


def _pack_commands(m: Dict[str, Any]) -> List[str]:
    cmds: List[str] = []
    apt = m.get("system_packages") or []
    if apt:
        cmds.append("sudo apt-get install -y " + " ".join(apt))
    vp = venv_path(m)
    if vp and (m.get("pip_groups") or m.get("kind") == "pip"):
        vargs = m.get("venv_args") or []
        cmds.append("python3 -m venv " + " ".join([*vargs, str(vp)]))
        for g in m.get("pip_groups") or []:
            idx = g.get("index_url")
            pkgs = g.get("packages") or []
            if pkgs:
                cmds.append(f"{vp}/bin/python -m pip install " + (f"--index-url {idx} " if idx else "") + " ".join(pkgs))
    for ext in m.get("external") or []:
        if ext.get("url") and ext.get("dest") and not str(ext.get("dest", "")).startswith("（"):
            cmds.append(f"git clone --depth 1 {ext['url']} {ext['dest']}  # 手工步骤，packctl 不自动执行")
    return cmds


def _plan_pack(m: Dict[str, Any], env: Dict[str, Any]) -> Dict[str, Any]:
    pid = m["id"]
    marker = read_marker(pid)
    vp = venv_path(m)
    return {
        "id": pid, "name": m.get("name"), "version": m.get("version"), "kind": m.get("kind"),
        "venv": str(vp) if vp else None, "venv_exists": venv_has_python(vp),
        "venv_args": m.get("venv_args") or [],
        "installed": bool(marker and not marker.get("corrupt")), "marker": marker,
        "depends_on": m.get("depends_on") or [], "system_packages": m.get("system_packages") or [],
        "pip_groups": m.get("pip_groups") or [], "external": m.get("external") or [],
        "manual_steps": m.get("manual_steps") or [],
        "manual_steps_blocking": bool(m.get("manual_steps_blocking", True)),
        "gpu_required": bool(m.get("gpu_required")),
        "arch": m.get("arch") or [], "size_gb": float(m.get("size_gb") or 0),
        "notes": m.get("notes", ""), "commands_preview": _pack_commands(m),
    }


def make_plan(ids: List[str], manifests: Dict[str, Dict[str, Any]], env: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    env = env or environment()
    order = resolve(ids, manifests)
    packs = [_plan_pack(manifests[pid], env) for pid in order]
    warnings: List[str] = []
    if not env["is_ubuntu"]:
        warnings.append(f"当前系统不是 Ubuntu（{env['os']}）；只能生成计划，不要执行 install。")
    if not env["python_ok"]:
        warnings.append(f"当前 Python {env['python']} 不在 3.10–3.13 范围；请改用系统 python3.10/3.11/3.12/3.13 建 venv。")
    if any(p["gpu_required"] for p in packs) and not env["nvidia_smi"]:
        warnings.append("所选能力包需要 NVIDIA GPU，但未检测到 nvidia-smi；请先装驱动或改用 train-client + 云 GPU。")
    if any(p["gpu_required"] for p in packs) and env["nvidia_smi"] and not env["gpus"]:
        warnings.append("检测到 nvidia-smi，但未解析到 GPU 型号/显存；请手动确认。")
    total = round(sum(p["size_gb"] for p in packs), 2)
    if env["disk_free_gb"] is not None and env["disk_free_gb"] < total * 1.2:
        warnings.append(f"磁盘余量 {env['disk_free_gb']}GB 小于预计下载 {total}GB 的 1.2 倍，安装可能失败。")
    if any(not env["commands"].get("git") for _ in [0]) and any(p["external"] for p in packs):
        warnings.append("未检测到 git；export-gguf/edge 包的外部仓库步骤需要 git。")
    if any(p["kind"] == "manual" for p in packs):
        warnings.append("所选包含手工能力包（RKNN/Jetson 等）：packctl 只登记，不会自动装工具链；请按 manual_steps 在对应主机执行。")
    return {
        "ok": True, "dry_run": True, "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "environment": env, "install_order": order, "packs": packs,
        "estimated_download_gb": total, "warnings": warnings,
    }


def print_plan(plan: Dict[str, Any]) -> None:
    env = plan["environment"]
    print("== 环境 ==")
    print(f"OS: {env['os']} | Ubuntu: {env['is_ubuntu']} | 架构: {env['arch']} | Python: {env['python']} | 磁盘余量: {env['disk_free_gb']}GB")
    print(f"GPU: {env['gpus'] or '未检测到'} | nvidia-smi: {env['nvidia_smi']} | 状态目录: {env['state_dir']}")
    print("\n== 安装顺序 ==")
    for pid in plan["install_order"]:
        p = next(x for x in plan["packs"] if x["id"] == pid)
        flags = []
        if p["installed"]:
            flags.append("已安装")
        if p["gpu_required"]:
            flags.append("需 NVIDIA GPU")
        if p["kind"] == "manual":
            flags.append("手工包")
        print(f"- {pid:12s} {p['name']}  [{', '.join(flags) or '待安装'}]  约 {p['size_gb']}GB")
        if p["venv"]:
            print(f"    venv: {p['venv']}{'（已存在）' if p['venv_exists'] else ''}")
        for cmd in p["commands_preview"]:
            print(f"    $ {cmd}")
        if p["manual_steps"]:
            blocking = p.get("manual_steps_blocking", True)
            print("    人工说明/后续步骤（不会自动执行，按需查看%s）：" % ("" if blocking else "；不阻塞安装"))
            for s in p["manual_steps"]:
                print(f"      - {s}")
    print(f"\n预计下载/占用：约 {plan['estimated_download_gb']}GB（以实际 wheel/模型为准）")
    if plan["warnings"]:
        print("\n== 警告 ==")
        for w in plan["warnings"]:
            print(f"- {w}")


def _run(cmd: List[str], env: Optional[Dict[str, str]] = None) -> None:
    print("+", " ".join(cmd), flush=True)
    r = subprocess.run(cmd, env=env, check=False)
    if r.returncode != 0:
        raise PackError(f"命令失败（exit {r.returncode}）：{' '.join(cmd)}")


def manual_pending_for(m: Dict[str, Any]) -> bool:
    """纯提示型说明（manual_steps_blocking=false）不计为待办。"""
    return bool((m.get("manual_steps") or m.get("external")) and m.get("manual_steps_blocking", True))


def _ensurepip_available() -> bool:
    """当前 Python 是否带 ensurepip（Kaggle 镜像通常没有）。"""
    probe = subprocess.run([sys.executable, "-c", "import ensurepip"], capture_output=True, text=True)
    return probe.returncode == 0


def _find_virtualenv_cmd(vp: Path, vargs: List[str]) -> Optional[List[str]]:
    """返回可用的 virtualenv 命令（PATH 或 python -m virtualenv）。"""
    if shutil.which("virtualenv"):
        return ["virtualenv", "-p", sys.executable, *vargs, str(vp)]
    probe = subprocess.run([sys.executable, "-m", "virtualenv", "--version"], capture_output=True, text=True)
    if probe.returncode == 0:
        return [sys.executable, "-m", "virtualenv", "-p", sys.executable, *vargs, str(vp)]
    return None


def _create_venv(vp: Path, vargs: List[str]) -> None:
    """创建 venv；ensurepip 缺失时优先直接用 virtualenv，避免先失败再重建的噪音。"""
    vp.parent.mkdir(parents=True, exist_ok=True)
    # Kaggle 等最小化镜像没有 ensurepip；直接走 virtualenv，避免先尝试 venv 产生
    # “ensurepip returned non-zero” 报错和半成品目录。
    if not _ensurepip_available():
        vcmd = _find_virtualenv_cmd(vp, vargs)
        if vcmd:
            print("检测到 ensurepip 不可用，直接用 virtualenv 创建 venv。")
            _run(vcmd)
            return
    try:
        _run([sys.executable, "-m", "venv", *vargs, str(vp)])
    except PackError:
        # venv 创建失败（可能是 ensurepip 缺失或其他原因）；尝试 virtualenv 兜底
        shutil.rmtree(vp, ignore_errors=True)
        vcmd = _find_virtualenv_cmd(vp, vargs)
        if not vcmd:
            raise PackError(
                "创建 venv 失败：缺少 ensurepip/python3-venv。"
                "Ubuntu 请先运行 `sudo apt-get install -y python3-venv`（install_prereqs.sh 已包含），"
                "或 `python3 -m pip install --user virtualenv` 后重试。"
            )
        print("venv 创建失败，改用 virtualenv 兜底。", file=sys.stderr)
        _run(vcmd)


def _install_pack(m: Dict[str, Any], args: argparse.Namespace, env: Dict[str, Any]) -> Dict[str, Any]:
    pid = m["id"]
    if m.get("gpu_required") and not env["nvidia_smi"] and not args.force:
        raise PackError(f"{pid} 需要 NVIDIA GPU；未检测到 nvidia-smi。装好驱动后重试，或加 --force 跳过检查。")
    if not env["python_ok"] and not args.force:
        raise PackError(f"Python {env['python']} 不在 3.10–3.13；请切换后重试，或加 --force。")
    vp = venv_path(m)
    # 1) apt
    apt = m.get("system_packages") or []
    if apt and not args.skip_apt:
        if not args.force and not shutil.which("sudo") and os.geteuid() != 0:
            raise PackError("需要 sudo/root 安装系统包；可加 --skip-apt 手工安装，或以 root 运行。")
        _run(["sudo", "apt-get", "install", "-y"] + apt)
    # 2) venv + pip
    if vp and (m.get("pip_groups") or m.get("kind") == "pip"):
        vargs = m.get("venv_args") or []
        if not vp.exists() or not venv_has_python(vp):
            if vp.exists():
                print(f"检测到上次会话残留的 venv（解释器缺失），自动删除并重建：{vp}", file=sys.stderr)
                shutil.rmtree(vp, ignore_errors=True)
            _create_venv(vp, vargs)
        pip_probe = subprocess.run([str(vp / "bin" / "python"), "-m", "pip", "--version"], capture_output=True, text=True)
        if pip_probe.returncode != 0:
            # 上次安装中断可能留下半成品 venv；删除并用 virtualenv/venv 重建
            print(f"检测到不完整 venv（pip 不可用），重建：{vp}", file=sys.stderr)
            shutil.rmtree(vp, ignore_errors=True)
            _create_venv(vp, vargs)
            pip_probe = subprocess.run([str(vp / "bin" / "python"), "-m", "pip", "--version"], capture_output=True, text=True)
            if pip_probe.returncode != 0:
                raise PackError(f"venv 重建后 pip 仍不可用：{vp}。请检查 python3-venv/virtualenv。")
        if not args.skip_pip:
            for g in m.get("pip_groups") or []:
                pkgs = g.get("packages") or []
                if not pkgs:
                    continue
                cmd = [str(vp / "bin" / "python"), "-m", "pip", "install", "--disable-pip-version-check"]
                if g.get("index_url"):
                    cmd += ["--index-url", g["index_url"]]
                cmd += pkgs
                _run(cmd)
    # 3) external/manual 只登记，不自动执行
    marker = {
        "id": pid, "version": m.get("version"), "name": m.get("name"),
        "installed_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "venv": str(vp) if vp else None,
        "manual_pending": manual_pending_for(m),
        "manual_steps_blocking": bool(m.get("manual_steps_blocking", True)),
        "manual_steps": m.get("manual_steps") or [], "external": m.get("external") or [],
        "skipped_apt": bool(args.skip_apt), "skipped_pip": bool(args.skip_pip),
        "notes": m.get("notes", ""),
    }
    MARKER_DIR.mkdir(parents=True, exist_ok=True)
    marker_path(pid).write_text(json.dumps(marker, ensure_ascii=False, indent=2), encoding="utf-8")
    return marker


def cmd_install(args: argparse.Namespace) -> int:
    manifests = load_manifests()
    ids = parse_packs(args.packs)
    order = resolve(ids, manifests)
    env = environment()
    plan = make_plan(ids, manifests, env)
    if not args.execute:
        print("[dry-run] 未带 --execute：只打印计划，不做任何修改。\n")
        print_plan(plan)
        print("\n要真正安装，请运行：python packs/packctl.py install --packs " + args.packs + " --execute --yes")
        return 0
    if not args.yes:
        raise PackError("--execute 需要同时带 --yes 确认。")
    if not env["is_ubuntu"] and not args.force:
        raise PackError(f"仅支持 Ubuntu；当前 {env['os']}。如确需在非 Ubuntu 上试跑，加 --force。")
    print(f"准备安装 {len(order)} 个能力包：{', '.join(order)}")
    print("警告：pip 安装可能下载数 GB；训练包会安装 CUDA 版 torch。按 Ctrl+C 可中止。")
    installed = []
    # 共享 venv 被重建时，所有共用该 venv 的包都要补装（例如 core 与 advisor）
    rebuild_venvs = set()
    for pid in order:
        vp = venv_path(manifests[pid])
        if vp and not venv_has_python(vp):
            rebuild_venvs.add(str(vp))
    for pid in order:
        mk = read_marker(pid)
        vp = venv_path(manifests[pid])
        import_bad = bool(manifests[pid].get("import_check")
                          and vp and venv_has_python(vp)
                          and not module_importable(vp, manifests[pid].get("import_check")))
        venv_missing = bool(vp and (not venv_has_python(vp) or str(vp) in rebuild_venvs or import_bad))
        if mk and not args.reinstall:
            if mk.get("version") == manifests[pid].get("version") and not venv_missing:
                print(f"\n===== 跳过已安装 {pid}（版本一致；如需重装加 --reinstall）=====")
                continue
            if venv_missing:
                print(f"\n===== {pid} 的 venv/关键依赖缺失（marker 还在），重新安装 =====")
            else:
                print(f"\n===== {pid} 清单版本变化：{mk.get('version')} → {manifests[pid].get('version')}，重新安装 =====")
                if manifests[pid].get("purge_on_upgrade"):
                    if vp and vp.exists():
                        shutil.rmtree(vp, ignore_errors=True)
                        print(f"已清理旧 venv：{vp}")
        print(f"\n===== 安装 {pid} =====")
        installed.append(_install_pack(manifests[pid], args, env))
    print("\n== 完成 ==")
    for mk in installed:
        print(f"- {mk['id']}: venv={mk['venv']} manual_pending={mk['manual_pending']}")
        if mk["manual_pending"]:
            print("  还有需要人工执行/确认的步骤，见 marker 或 `packctl status`。")
    print(f"marker 目录：{MARKER_DIR}")
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    manifests = load_manifests()
    plan = make_plan(parse_packs(args.packs), manifests)
    if args.json:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    else:
        print_plan(plan)
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    manifests = load_manifests()
    env = environment()
    rows = []
    for pid, m in manifests.items():
        mk = read_marker(pid)
        rows.append({"id": pid, "name": m.get("name"), "version": m.get("version"), "kind": m.get("kind"),
                     "gpu_required": bool(m.get("gpu_required")), "size_gb": m.get("size_gb"),
                     "installed": bool(mk and not mk.get("corrupt")), "manual_pending": bool(mk and mk.get("manual_pending")) if mk else False,
                     "notes": m.get("notes", "")})
    if args.json:
        print(json.dumps({"environment": env, "packs": rows}, ensure_ascii=False, indent=2))
        return 0
    print(f"{'ID':14s} {'名称':34s} {'大小GB':>7s}  {'GPU':>4s}  {'已安装':>5s}  说明")
    for r in rows:
        print(f"{r['id']:14s} {str(r['name'])[:32]:34s} {float(r['size_gb'] or 0):7.1f}  {'是' if r['gpu_required'] else '否':>4s}  {'是' if r['installed'] else '否':>5s}  {r['notes'][:40]}")
    print(f"\n状态目录：{STATE_DIR}；可用 `plan --packs core,advisor` 预检。")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    manifests = load_manifests()
    env = environment()
    out = {"environment": env, "markers": {}, "manifests": list(manifests)}
    for pid in manifests:
        mk = read_marker(pid)
        out["markers"][pid] = {"installed": bool(mk and not mk.get("corrupt")), "marker": mk}
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(f"状态目录：{STATE_DIR}")
        for pid, v in out["markers"].items():
            if v["installed"]:
                mk = v["marker"]
                print(f"- {pid}: 已安装 {mk.get('installed_at')}；venv={mk.get('venv')}；manual_pending={mk.get('manual_pending')}")
            else:
                print(f"- {pid}: 未安装")
    return 0


def cmd_uninstall(args: argparse.Namespace) -> int:
    manifests = load_manifests()
    ids = resolve(parse_packs(args.packs), manifests)
    if not args.execute:
        print("[dry-run] 将移除以下 marker：" + ", ".join(ids))
        print("（不会删除 venv，除非加 --purge-venv）")
        return 0
    if not args.yes:
        raise PackError("--execute 需要同时带 --yes 确认。")
    for pid in ids:
        mk = read_marker(pid)
        if marker_path(pid).exists():
            marker_path(pid).unlink()
            print(f"- 移除 marker：{pid}")
        else:
            print(f"- 未安装：{pid}")
        if args.purge_venv:
            vp = venv_path(manifests[pid])
            if vp and vp.exists():
                shutil.rmtree(vp)
                print(f"- 删除 venv：{vp}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Edge Workbench 依赖能力包管理器（默认 dry-run）")
    sub = p.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("list", help="列出能力包")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_list)
    sp = sub.add_parser("plan", help="预检并生成安装计划（只读）")
    sp.add_argument("--packs", default=DEFAULT_PACKS, help="逗号分隔，如 core,advisor,train-cuda")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_plan)
    sp = sub.add_parser("status", help="查看安装 marker")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_status)
    sp = sub.add_parser("install", help="安装能力包（默认 dry-run）")
    sp.add_argument("--packs", required=True)
    sp.add_argument("--execute", action="store_true")
    sp.add_argument("--yes", action="store_true")
    sp.add_argument("--skip-apt", action="store_true")
    sp.add_argument("--skip-pip", action="store_true")
    sp.add_argument("--reinstall", action="store_true", help="忽略已有 marker，重新安装")
    sp.add_argument("--force", action="store_true", help="跳过 Ubuntu/GPU/Python 检查（危险）")
    sp.set_defaults(func=cmd_install)
    sp = sub.add_parser("uninstall", help="移除 marker / 可选删除 venv")
    sp.add_argument("--packs", required=True)
    sp.add_argument("--execute", action="store_true")
    sp.add_argument("--yes", action="store_true")
    sp.add_argument("--purge-venv", action="store_true")
    sp.set_defaults(func=cmd_uninstall)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except PackError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\n已中断。", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
