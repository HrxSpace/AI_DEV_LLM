#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成训练/导出产物的 provenance.json（环境、git、模型、adapter、训练参数）。"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as md
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


TRAIN_ARG_KEYS = [
    "model", "dataset", "val_dataset", "tuner", "torch_dtype", "attn_impl",
    "max_length", "learning_rate", "num_train_epochs", "per_device_train_batch_size",
    "gradient_accumulation_steps", "lora_rank", "lora_alpha", "lora_dropout",
    "target_modules", "model_name", "model_author", "output_dir", "seed",
]

PACKAGES = [
    "ms_swift", "ms-swift", "twinkle-kit", "twinkle-client", "peft", "transformers",
    "accelerate", "deepspeed", "torchao", "datasets", "ray", "triton", "qwen_vl_utils",
]


def sha256_file(path: Path) -> Optional[str]:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def newest(paths: List[Path]) -> Optional[Path]:
    if not paths:
        return None
    return max(paths, key=lambda p: p.stat().st_mtime)


def read_json(path: Optional[Path]) -> Dict[str, Any]:
    if not path or not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def git_info(repo: Path) -> Dict[str, Any]:
    out: Dict[str, Any] = {"commit": None, "branch": None, "dirty": None}
    try:
        out["commit"] = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=10, check=False).stdout.strip() or None
        out["branch"] = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, timeout=10, check=False).stdout.strip() or None
        status = subprocess.run(
            ["git", "-C", str(repo), "status", "--porcelain"],
            capture_output=True, text=True, timeout=10, check=False).stdout
        out["dirty"] = bool(status.strip())
    except Exception:
        pass
    return out


def manifest_version(path: Path) -> Optional[str]:
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    try:
        import yaml  # type: ignore
        m = yaml.safe_load(text) or {}
        return m.get("version")
    except Exception:
        m = re.search(r"^version:\s*[\"']?([^\"'\s]+)", text, re.M)
        return m.group(1) if m else None


def package_versions() -> Dict[str, str]:
    out: Dict[str, str] = {}
    for name in PACKAGES:
        try:
            out[name] = md.version(name)
        except Exception:
            continue
    try:
        import torch  # type: ignore
        out["torch"] = torch.__version__
    except Exception:
        try:
            out["torch"] = md.version("torch")
        except Exception:
            pass
    return out


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="生成 provenance.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--state", required=True)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--manifest", default="")
    args = ap.parse_args(argv)

    state = Path(args.state)
    repo = Path(args.repo)
    train_root = state / "trainbench" / "train"
    adapter_config_path = newest(list(train_root.rglob("adapter_config.json"))) if train_root.exists() else None
    adapter_cfg = read_json(adapter_config_path)
    adapter_dir = adapter_config_path.parent if adapter_config_path else None
    adapter_files = []
    if adapter_dir:
        for name in ("adapter_model.safetensors", "adapter_model.bin"):
            p = adapter_dir / name
            if p.is_file():
                adapter_files.append({"name": name, "size_bytes": p.stat().st_size, "sha256": sha256_file(p)})
    args_json_path = newest(list(train_root.rglob("args.json"))) if train_root.exists() else None
    args_json = read_json(args_json_path)
    training_args = {k: args_json[k] for k in TRAIN_ARG_KEYS if k in args_json}

    payload: Dict[str, Any] = {
        "generated_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "git": git_info(repo),
        "manifest_version": manifest_version(Path(args.manifest)) if args.manifest else None,
        "package_versions": package_versions(),
        "adapter": {
            "config_path": str(adapter_config_path) if adapter_config_path else None,
            "dir": str(adapter_dir) if adapter_dir else None,
            "r": adapter_cfg.get("r"),
            "lora_alpha": adapter_cfg.get("lora_alpha"),
            "peft_type": adapter_cfg.get("peft_type"),
            "target_modules": adapter_cfg.get("target_modules"),
            "base_model_name_or_path": adapter_cfg.get("base_model_name_or_path"),
            "files": adapter_files,
        },
        "training_args_path": str(args_json_path) if args_json_path else None,
        "training_args": training_args,
        "notes": [
            "包版本来自当前 Python 环境；torch/transformers/peft/datasets 可能来自 Kaggle 系统镜像。",
            "training_args 仅保留白名单字段；完整参数见 args.json。",
        ],
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"provenance: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
