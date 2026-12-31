#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""领域 held-out 评测：给 swift infer 的本地输出打分（复用 eval_openai.py 的指标）。

用法：
  python eval_domain.py --emit-prompts domain_prompts.jsonl
  python eval_domain.py --base base_out.jsonl --lora lora_out.jsonl \
      --out-md domain_report.md --out-json domain_report.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

EVAL_DIR = Path(__file__).resolve().parents[3] / "eval"
if str(EVAL_DIR) not in sys.path:
    sys.path.insert(0, str(EVAL_DIR))
import eval_openai as eo  # noqa: E402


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


def summarize(gold: List[Dict[str, Any]], outputs: List[Dict[str, Any]]) -> Dict[str, Any]:
    if len(outputs) != len(gold):
        raise SystemExit(f"输出行数 {len(outputs)} 与 gold 行数 {len(gold)} 不一致；请检查推理是否完整。")
    results = []
    for sample, out in zip(gold, outputs):
        content = extract_response(out)
        sc = eo.score_sample(sample, content)
        results.append({
            "id": sample["id"], "category": sample["category"],
            "question": next((m.get("content", "") for m in sample["messages"] if m.get("role") == "user"), ""),
            "response": content, **sc,
        })
    n = len(results)
    passed = [bool(r["passed"]) for r in results]
    kw_vals = [r["keyword_recall"] for r in results if r.get("keyword_recall") is not None]
    json_vals = [r["json_valid"] for r in results if r.get("json_valid") is not None]
    by_cat = {}
    for cat in sorted({r["category"] for r in results}):
        grp = [r for r in results if r["category"] == cat]
        by_cat[cat] = {
            "n": len(grp),
            "passed": sum(1 for r in grp if r["passed"]),
            "pass_rate": round(sum(1 for r in grp if r["passed"]) / len(grp), 4),
        }
    return {
        "n": n,
        "passed": sum(passed),
        "pass_rate": round(sum(passed) / n, 4) if n else 0.0,
        "pass_rate_ci95": eo.bootstrap_ci(passed),
        "avg_keyword_recall": round(sum(kw_vals) / len(kw_vals), 4) if kw_vals else None,
        "json_valid_rate": round(sum(1 for x in json_vals if x) / len(json_vals), 4) if json_vals else None,
        "by_category": by_cat,
        "results": results,
    }


def markdown(gold_path: str, base: Optional[Dict[str, Any]], lora: Optional[Dict[str, Any]]) -> str:
    lines = [
        "# 领域 held-out 评测",
        "",
        f"- Gold：`{gold_path}`",
        "- 指标：`must_include` 全部命中且 JSON 合法（若要求）；无必含项时看关键词/参考回答。",
        "",
        "| 模型 | n | 通过率 | 95% CI | 关键词召回 | JSON 合法率 |",
        "| --- | ---: | ---: | --- | ---: | ---: |",
    ]
    for label, s in (("BASE", base), ("LORA", lora)):
        if s is None:
            lines.append(f"| {label} | - | - | - | - | - |")
            continue
        ci = s.get("pass_rate_ci95")
        ci_s = f"[{ci[0]:.2f}, {ci[1]:.2f}]" if ci else "-"
        kw = f"{s['avg_keyword_recall']:.1%}" if s.get("avg_keyword_recall") is not None else "-"
        js = f"{s['json_valid_rate']:.1%}" if s.get("json_valid_rate") is not None else "-"
        lines.append(f"| {label} | {s['n']} | {s['pass_rate']:.1%} | {ci_s} | {kw} | {js} |")
    lines += ["", "## 分类通过率", "", "| category | BASE | LORA |", "| --- | ---: | ---: |"]
    cats = sorted(set((base or {}).get("by_category", {})) | set((lora or {}).get("by_category", {})))
    for cat in cats:
        b = base["by_category"].get(cat) if base else None
        l = lora["by_category"].get(cat) if lora else None
        lines.append(f"| {cat} | {b['pass_rate']:.1%} | {l['pass_rate']:.1%} |" if b and l
                     else f"| {cat} | {b['pass_rate']:.1%} | - |" if b
                     else f"| {cat} | - | {l['pass_rate']:.1%} |")
    if lora:
        fails = [r for r in lora["results"] if not r["passed"]]
        lines += ["", "## LORA 失败样本", ""]
        if not fails:
            lines.append("- 无")
        for r in fails:
            lines += [f"### {r['id']} · {r['category']}", "", f"**Q：** {r['question']}", "",
                      f"**A：** {r['response'][:500] or '（空）'}", ""]
            if r.get("missing"):
                lines.append(f"- 缺失必含项：{r['missing']}")
            if r.get("json_valid") is False:
                lines.append("- JSON 不合法")
            lines.append("")
    lines += ["> 说明：关键词/必含项为字符串匹配，可能被同义表达绕过；正式验收请结合人工盲评/LLM-judge。", ""]
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    here = Path(__file__).resolve()
    default_gold = here.parents[3] / "samples" / "gold_domain.jsonl"
    ap = argparse.ArgumentParser(description="领域 held-out 评测")
    ap.add_argument("--gold", default=str(default_gold))
    ap.add_argument("--emit-prompts", metavar="FILE")
    ap.add_argument("--base")
    ap.add_argument("--lora")
    ap.add_argument("--out-md")
    ap.add_argument("--out-json")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--min-pass", type=float, default=0.8)
    args = ap.parse_args(argv)

    gold = eo.load_gold(args.gold)
    if args.emit_prompts:
        with open(args.emit_prompts, "w", encoding="utf-8") as f:
            for sample in gold:
                f.write(json.dumps({"messages": sample["messages"]}, ensure_ascii=False) + "\n")
        print(f"wrote {len(gold)} prompts -> {args.emit_prompts}")
        return 0

    if not args.base and not args.lora:
        ap.error("需要 --emit-prompts 或至少提供 --base/--lora")
    base = summarize(gold, load_outputs(args.base)) if args.base else None
    lora = summarize(gold, load_outputs(args.lora)) if args.lora else None
    md = markdown(args.gold, base, lora)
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
        print(f"LORA 领域通过率：{lora['pass_rate']:.1%}（{lora['passed']}/{lora['n']}）")
        if args.strict and lora["pass_rate"] < args.min_pass:
            print(f"[FAIL] 领域通过率低于阈值 {args.min_pass:.0%}", file=sys.stderr)
            return 1
    if args.out_md:
        print(f"报告：{args.out_md}")
    if args.out_json:
        print(f"JSON：{args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
