#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""准备领域 held-out 评测集（纯标准库）。

- 校验 samples/prepared 的 train/val/test 切分：非空、messages 结构、group 不跨 split；
- 合并 curated gold（samples/gold_domain.jsonl）与 prepared/test（可选 val）；
- 从参考回答中按领域词表抽取 keywords（不自动生成 must_include，避免过严）；
- 检查 gold 问题是否与训练/验证集完全相同（泄漏检查）；
- 输出 domain_gold.jsonl、train/val/test 副本与 stats.json。

示例：
  python prepare_domain_eval.py --out-dir /kaggle/working/edge-workbench/state/datasets/domain
  python prepare_domain_eval.py --include-val --out-dir ...
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional


DOMAIN_TERMS = [
    "排气温度", "冷却水", "冷却风", "冷却", "散热器", "环境温度", "润滑油", "油品", "油位", "油滤",
    "油分芯", "油气分离器", "压差", "回油管", "传感器", "温度传感器", "压力传感器", "控制器", "报警",
    "停机", "断电", "挂牌", "盘车", "电机", "绝缘", "接线", "接触器", "热继电器", "变频器", "过流",
    "电流", "电压", "相序", "风扇", "扇叶", "继电器", "供电", "皮带", "联轴器", "地脚螺栓", "轴承",
    "噪音", "振动", "泄漏", "用气量", "进气阀", "电磁阀", "空气滤芯", "滤芯", "油分", "管道", "阀门",
    "主机", "更换", "清洗", "点检", "保养", "负载", "压力", "流量", "温度", "检查", "排查",
]


def norm(s: Any) -> str:
    return "".join(unicodedata.normalize("NFC", str(s or "")).split()).casefold()


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8-sig") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise SystemExit(f"{path} 第 {i} 行 JSON 解析失败：{e}")
    return rows


def validate_messages(rows: List[Dict[str, Any]], name: str) -> None:
    if not rows:
        raise SystemExit(f"{name} 为空")
    for i, r in enumerate(rows, 1):
        msgs = r.get("messages")
        if not isinstance(msgs, list) or not msgs:
            raise SystemExit(f"{name} 第 {i} 行缺少 messages")
        for m in msgs:
            if not isinstance(m, dict) or m.get("role") not in {"system", "user", "assistant"}:
                raise SystemExit(f"{name} 第 {i} 行存在非法 role：{m}")
            if not isinstance(m.get("content"), str):
                raise SystemExit(f"{name} 第 {i} 行 content 不是字符串")
        if not any(m.get("role") == "user" for m in msgs):
            raise SystemExit(f"{name} 第 {i} 行没有 user 消息")


def user_text(row: Dict[str, Any]) -> str:
    return "\n".join(str(m.get("content", "")) for m in row.get("messages") or []
                     if m.get("role") == "user")


def reference_text(row: Dict[str, Any]) -> str:
    return "\n".join(str(m.get("content", "")) for m in row.get("messages") or []
                     if m.get("role") == "assistant")


def prompt_messages(row: Dict[str, Any]) -> List[Dict[str, str]]:
    """评测时只保留 system/user，不把 assistant 参考答案喂给模型。"""
    return [{"role": m["role"], "content": m["content"]} for m in row.get("messages") or []
            if m.get("role") in {"system", "user"}]


def keywords_for(question: str, answer: str) -> List[str]:
    hits = [t for t in DOMAIN_TERMS if t in answer]
    if not hits:
        hits = [t for t in DOMAIN_TERMS if t in question][:4]
    # 去重且保持顺序，限制数量，避免一个回答塞进过多泛词
    out = []
    for t in hits:
        if t not in out:
            out.append(t)
    return out[:6]


def main(argv: Optional[List[str]] = None) -> int:
    root = Path(__file__).resolve().parents[3]
    default_prepared = root / "samples" / "prepared"
    default_gold = root / "samples" / "gold_domain.jsonl"
    default_out = (Path(os.environ["EDGE_HOME"]) / "state" / "datasets" / "domain"
                   if os.environ.get("EDGE_HOME") else Path.cwd() / "domain_eval")
    ap = argparse.ArgumentParser(description="准备领域 held-out 评测集")
    ap.add_argument("--prepared-dir", default=str(default_prepared))
    ap.add_argument("--gold", default=str(default_gold), help="curated gold JSONL")
    ap.add_argument("--out-dir", default=str(default_out))
    ap.add_argument("--include-val", action="store_true", help="把 prepared/val 也加入 gold")
    args = ap.parse_args(argv)

    prepared = Path(args.prepared_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    splits: Dict[str, List[Dict[str, Any]]] = {}
    for name in ("train", "val", "test"):
        p = prepared / f"{name}.jsonl"
        if not p.exists():
            raise SystemExit(f"缺少切分文件：{p}")
        rows = load_jsonl(p)
        validate_messages(rows, name)
        splits[name] = rows
        shutil.copyfile(p, out_dir / f"{name}.jsonl")

    groups = {name: {str(r.get("group") or "default") for r in rows} for name, rows in splits.items()}
    overlap = {}
    for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
        common = sorted(groups[a] & groups[b])
        if common:
            overlap[f"{a}/{b}"] = common

    train_questions = {norm(user_text(r)) for r in splits["train"]}
    gold_rows: List[Dict[str, Any]] = []
    seen = set()
    if Path(args.gold).exists():
        for r in load_jsonl(Path(args.gold)):
            msgs = r.get("messages")
            if not isinstance(msgs, list):
                q = r.get("question", r.get("prompt", r.get("user")))
                msgs = [{"role": "user", "content": str(q)}] if q is not None else []
            if not msgs:
                continue
            row = {
                "id": str(r.get("id") or f"gold-{len(gold_rows) + 1}"),
                "category": str(r.get("category") or "curated"),
                "messages": [m for m in msgs if m.get("role") in {"system", "user"}],
                "reference": r.get("reference", r.get("answer", r.get("expected"))),
                "must_include": list(r.get("must_include") or []),
                "keywords": list(r.get("keywords") or []),
                "json_required": bool(r.get("json_required", False)),
                "source": "curated",
            }
            key = norm(user_text(row))
            if key and key not in seen:
                seen.add(key)
                gold_rows.append(row)

    extra_splits = ["test"] + (["val"] if args.include_val else [])
    for name in extra_splits:
        for r in splits[name]:
            q = user_text(r)
            key = norm(q)
            if not key or key in seen:
                continue
            seen.add(key)
            ans = reference_text(r)
            gold_rows.append({
                "id": f"{name}-{r.get('id') or len(gold_rows) + 1}",
                "category": str(r.get("group") or name),
                "messages": prompt_messages(r),
                "reference": ans,
                "must_include": [],
                "keywords": keywords_for(q, ans),
                "json_required": False,
                "source": name,
            })

    with (out_dir / "domain_gold.jsonl").open("w", encoding="utf-8") as f:
        for r in gold_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    leaked_train = [r["id"] for r in gold_rows if norm(user_text(r)) in train_questions]
    included_val = [r["id"] for r in gold_rows if r["source"] == "val"]
    stats = {
        "prepared_dir": str(prepared),
        "splits": {name: {"n": len(rows), "groups": sorted(groups[name])} for name, rows in splits.items()},
        "group_overlap": overlap,
        "gold": {
            "n": len(gold_rows),
            "by_source": dict(Counter(r["source"] for r in gold_rows)),
            "by_category": dict(Counter(r["category"] for r in gold_rows)),
            "must_include_rows": sum(1 for r in gold_rows if r["must_include"]),
            "json_required_rows": sum(1 for r in gold_rows if r["json_required"]),
            "exact_leak_to_train": leaked_train,
            "included_val_rows": included_val,
        },
        "include_val": bool(args.include_val),
        "notes": [
            "prepared/test 生成的行只给 keywords（任意命中），must_include 留空，避免自动标注过严。",
            "curated gold 保留原 must_include/keywords/json_required。",
            "若 --include-val，val 也会进入 gold；如果 val 用于调参，最终 held-out 请只用 test。",
            "正式验收请人工复核 must_include/keywords，并优先使用领域专家标注。",
        ],
    }
    (out_dir / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    if overlap:
        print(f"[WARN] group 跨 split 重叠：{overlap}", file=os.sys.stderr)
    if leaked_train:
        print(f"[WARN] gold 问题与 train 完全相同：{leaked_train}", file=os.sys.stderr)
    print(f"输出：{out_dir / 'domain_gold.jsonl'}（{len(gold_rows)} 条）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
