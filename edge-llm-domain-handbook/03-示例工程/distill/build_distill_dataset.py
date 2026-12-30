#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把教师模型生成的原始蒸馏数据过滤/整理为 SFT 训练数据（纯标准库）。

输入：generate_distill_data.py 的输出（或任何含 messages + assistant 的 JSONL）
输出：{"id","messages":[...],"meta":{...}} JSONL，可直接交给 prepare_dataset.py 或训练框架。

常用过滤：无错误、assistant 非空、长度范围、可选去重、可选把 reasoning_content 写入 <think> 块
（注意：只有你的训练/推理 chat template 与 <think> 协议匹配时才启用 --include-reasoning）。

示例：
  python build_distill_dataset.py --input raw_distill.jsonl --output sft_distill.jsonl --min-chars 20 --max-chars 8000
  python build_distill_dataset.py --input raw_distill.jsonl --output sft_distill_think.jsonl --include-reasoning
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from typing import Any, Dict, List, Optional


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="过滤教师蒸馏数据并整理为 SFT 格式")
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--min-chars", type=int, default=10, help="assistant 回复最少字符数（默认 10）")
    ap.add_argument("--max-chars", type=int, default=20000, help="assistant 回复最多字符数（默认 20000）")
    ap.add_argument("--include-reasoning", action="store_true", help="把 reasoning_content 写成 <think>...</think> 前缀")
    ap.add_argument("--system-prompt", default="", help="可选：为没有 system 的样本添加统一 system 提示词")
    ap.add_argument("--max-reasoning-chars", type=int, default=8000, help="推理内容超过此长度则丢弃该样本（防止超长 CoT）")
    ap.add_argument("--dedup", action="store_true", default=True)
    ap.add_argument("--no-dedup", dest="dedup", action="store_false")
    args = ap.parse_args(argv)

    stats: Counter = Counter()
    seen = set()
    out_rows: List[Dict[str, Any]] = []
    with open(args.input, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            stats["raw"] += 1
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                stats["invalid_json"] += 1
                continue
            if obj.get("error"):
                stats["teacher_error"] += 1
                continue
            msgs = obj.get("messages")
            if not isinstance(msgs, list) or not msgs or msgs[-1].get("role") != "assistant":
                stats["missing_assistant"] += 1
                continue
            if any(m.get("role") not in ("system", "user", "assistant") or not str(m.get("content", "")).strip() for m in msgs):
                stats["empty_or_bad_message"] += 1
                continue
            assistant_text = str(msgs[-1].get("content", "")).strip()
            if len(assistant_text) < args.min_chars:
                stats["too_short"] += 1
                continue
            if len(assistant_text) > args.max_chars:
                stats["too_long"] += 1
                continue
            reasoning = str(obj.get("reasoning_content") or "").strip()
            if args.include_reasoning and reasoning:
                if len(reasoning) > args.max_reasoning_chars:
                    stats["reasoning_too_long"] += 1
                    continue
                assistant_text = f"<think>\n{reasoning}\n</think>\n\n{assistant_text}"
            new_msgs = [dict(m) for m in msgs[:-1]] + [{"role": "assistant", "content": assistant_text}]
            if args.system_prompt and not any(m["role"] == "system" for m in new_msgs):
                new_msgs.insert(0, {"role": "system", "content": args.system_prompt})
            if args.dedup:
                key = hashlib.sha256(json.dumps([(m["role"], m["content"]) for m in new_msgs], ensure_ascii=False).encode("utf-8")).hexdigest()
                if key in seen:
                    stats["duplicates"] += 1
                    continue
                seen.add(key)
            meta = {
                "teacher": obj.get("teacher", ""),
                "finish_reason": obj.get("finish_reason", ""),
                "usage": obj.get("usage", {}),
                "source_meta": obj.get("source_meta", {}),
                "has_reasoning": bool(reasoning),
                "reasoning_included": bool(args.include_reasoning and reasoning),
            }
            out_rows.append({"id": str(obj.get("id") or f"distill-{stats['raw']}"), "messages": new_msgs, "meta": meta})
            stats["kept"] += 1

    with open(args.output, "w", encoding="utf-8") as f:
        for r in out_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps(dict(stats), ensure_ascii=False, indent=2))
    print(f"输出：{args.output}（{len(out_rows)} 条）")
    return 0 if out_rows else 1


if __name__ == "__main__":
    raise SystemExit(main())
