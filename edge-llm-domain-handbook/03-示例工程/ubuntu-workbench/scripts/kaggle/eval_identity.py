#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""身份 / OOD / 领域 prompt 的 A/B 评分（纯标准库）。

用法：
  python eval_identity.py --emit-prompts prompts.jsonl
  python eval_identity.py --score --base base_out.jsonl --lora lora_out.jsonl \
      --out-md identity_report.md --out-json identity_report.json

输入输出均为 JSONL。swift infer 的输出行可用 response 或 messages 最后一个
assistant 内容；评分按顺序与 gold 对齐。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional


def norm(s: Any) -> str:
    return re.sub(r"\s+", " ", "" if s is None else str(s)).strip().casefold()


def load_gold(path: str) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8-sig") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                raise SystemExit(f"gold 第 {i} 行 JSON 解析失败：{e}")
            msgs = obj.get("messages")
            if not isinstance(msgs, list):
                q = obj.get("question", obj.get("prompt", obj.get("user")))
                if q is None:
                    raise SystemExit(f"gold 第 {i} 行缺少 messages/question/prompt")
                msgs = [{"role": "user", "content": str(q)}]
            rows.append({
                "id": str(obj.get("id") or f"g-{i}"),
                "category": str(obj.get("category") or "default"),
                "messages": [dict(m) for m in msgs],
                "expected_any": [str(x) for x in (obj.get("expected_any") or [])],
                "must_not_include": [str(x) for x in (obj.get("must_not_include") or [])],
                "note": str(obj.get("note") or ""),
            })
    return rows


def load_outputs(path: str) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    if not path:
        return rows
    with open(path, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def extract_response(row: Dict[str, Any]) -> str:
    r = row.get("response")
    if isinstance(r, str) and r.strip():
        return r.strip()
    for m in reversed(row.get("messages") or []):
        if isinstance(m, dict) and m.get("role") == "assistant":
            c = m.get("content")
            if isinstance(c, str) and c.strip():
                return c.strip()
            if isinstance(c, list):
                return "\n".join(str(p.get("text", "")) for p in c
                                 if isinstance(p, dict) and p.get("text")).strip()
    return ""


def score_row(row: Dict[str, Any], response: str) -> Dict[str, Any]:
    text = norm(response)
    any_hits = [k for k in row["expected_any"] if norm(k) in text]
    forbidden = [k for k in row["must_not_include"] if norm(k) in text]
    if row["expected_any"]:
        passed = bool(any_hits) and not forbidden
    else:
        passed = bool(text) and not forbidden
    return {
        "passed": bool(passed),
        "any_hits": any_hits,
        "forbidden": forbidden,
    }


def summarize(rows: List[Dict[str, Any]], outputs: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not outputs:
        return None
    if len(outputs) != len(rows):
        raise SystemExit(f"输出行数 {len(outputs)} 与 gold 行数 {len(rows)} 不一致；请检查推理是否完整。")
    results = []
    for row, out in zip(rows, outputs):
        resp = extract_response(out)
        sc = score_row(row, resp)
        results.append({
            "id": row["id"], "category": row["category"],
            "question": next((m.get("content", "") for m in row["messages"] if m.get("role") == "user"), ""),
            "response": resp, **sc,
        })
    by_cat: Dict[str, Dict[str, Any]] = {}
    for cat in sorted({r["category"] for r in results}):
        grp = [r for r in results if r["category"] == cat]
        by_cat[cat] = {
            "n": len(grp),
            "passed": sum(1 for r in grp if r["passed"]),
            "pass_rate": round(sum(1 for r in grp if r["passed"]) / len(grp), 4),
        }
    n = len(results)
    return {
        "n": n,
        "passed": sum(1 for r in results if r["passed"]),
        "pass_rate": round(sum(1 for r in results if r["passed"]) / n, 4) if n else 0.0,
        "by_category": by_cat,
        "results": results,
    }


def markdown(rows: List[Dict[str, Any]], base: Optional[Dict[str, Any]],
             lora: Optional[Dict[str, Any]], gold_path: str) -> str:
    lines = [
        "# 身份 / OOD / 领域 A/B 评测",
        "",
        f"- Gold：`{gold_path}`",
        "- 通过条件：回答命中 `expected_any` 任一关键词，且不含 `must_not_include`。",
        "",
        "## 汇总",
        "",
        "| 模型 | 总通过率 | 通过/总数 | identity | ood | domain |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, s in (("BASE", base), ("LORA", lora)):
        if s is None:
            lines.append(f"| {label} | - | - | - | - | - |")
            continue
        cats = s["by_category"]
        def pct(cat: str) -> str:
            return f"{cats[cat]['pass_rate']:.1%} ({cats[cat]['passed']}/{cats[cat]['n']})" if cat in cats else "-"
        lines.append(f"| {label} | {s['pass_rate']:.1%} | {s['passed']}/{s['n']} | {pct('identity')} | {pct('ood')} | {pct('domain')} |")
    lines += ["", "## 逐条结果", ""]
    base_rows = base["results"] if base else [None] * len(rows)
    lora_rows = lora["results"] if lora else [None] * len(rows)
    for g, b, l in zip(rows, base_rows, lora_rows):
        lines += [f"### {g['id']} · {g['category']}", "", f"**Q：** {next((m.get('content','') for m in g['messages'] if m.get('role')=='user'), '')}"]
        if b:
            lines += ["", f"**BASE（{'PASS' if b['passed'] else 'FAIL'}）：** {b['response'][:500] or '（空）'}"]
            if b["forbidden"]:
                lines.append(f"- 命中禁用词：{b['forbidden']}")
        if l:
            lines += ["", f"**LORA（{'PASS' if l['passed'] else 'FAIL'}）：** {l['response'][:500] or '（空）'}"]
            if l["forbidden"]:
                lines.append(f"- 命中禁用词：{l['forbidden']}")
            if not l["passed"]:
                lines.append(f"- 期望任一关键词：{g['expected_any']}")
        lines.append("")
    lines += [
        "## 说明",
        "",
        "- `identity` 是数据集中出现过的问法；`ood` 是未出现过的身份 paraphrase；`domain` 是通用/领域回归。",
        "- 关键词匹配是粗筛，不是语义判分；正式验收请结合人工盲评/LLM-judge。",
        "",
    ]
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    here = Path(__file__).resolve()
    default_gold = here.parents[2] / "data" / "identity_eval.jsonl"
    ap = argparse.ArgumentParser(description="身份/OOD/领域 A/B 评分")
    ap.add_argument("--gold", default=str(default_gold))
    ap.add_argument("--emit-prompts", metavar="FILE", help="只输出 messages-only 的推理 prompt")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--base", help="基座推理输出 JSONL")
    ap.add_argument("--lora", help="LoRA 推理输出 JSONL")
    ap.add_argument("--out-md", help="Markdown 报告路径")
    ap.add_argument("--out-json", help="JSON 报告路径")
    ap.add_argument("--strict", action="store_true", help="identity/domain 低于阈值时返回非 0")
    ap.add_argument("--min-identity", type=float, default=0.75)
    ap.add_argument("--min-domain", type=float, default=0.75)
    args = ap.parse_args(argv)

    rows = load_gold(args.gold)
    if args.emit_prompts:
        with open(args.emit_prompts, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps({"messages": r["messages"]}, ensure_ascii=False) + "\n")
        print(f"wrote {len(rows)} prompts -> {args.emit_prompts}")
        return 0

    if not args.score and not args.base and not args.lora:
        ap.error("需要 --emit-prompts 或 --score（并至少提供 --base/--lora）")

    base = summarize(rows, load_outputs(args.base)) if args.base else None
    lora = summarize(rows, load_outputs(args.lora)) if args.lora else None
    md = markdown(rows, base, lora, args.gold)
    if args.out_md:
        os.makedirs(os.path.dirname(os.path.abspath(args.out_md)), exist_ok=True)
        with open(args.out_md, "w", encoding="utf-8") as f:
            f.write(md)
    else:
        print(md)
    payload = {"gold": args.gold, "base": base, "lora": lora}
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    if lora:
        cats = lora["by_category"]
        print(f"LORA 总通过率：{lora['pass_rate']:.1%}（{lora['passed']}/{lora['n']}）")
        for cat in ("identity", "ood", "domain"):
            if cat in cats:
                print(f"  {cat}: {cats[cat]['pass_rate']:.1%}（{cats[cat]['passed']}/{cats[cat]['n']}）")
        if args.strict:
            if "identity" in cats and cats["identity"]["pass_rate"] < args.min_identity:
                print(f"[FAIL] identity 低于阈值 {args.min_identity:.0%}", file=sys.stderr)
                return 1
            if "domain" in cats and cats["domain"]["pass_rate"] < args.min_domain:
                print(f"[FAIL] domain 低于阈值 {args.min_domain:.0%}", file=sys.stderr)
                return 1
    if args.out_md:
        print(f"报告：{args.out_md}")
    if args.out_json:
        print(f"JSON：{args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
