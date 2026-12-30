#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""领域 SFT / 蒸馏数据预处理工具（纯标准库，可离线运行）。

功能：
  1. 读取多种常见 JSONL 原始格式并归一化为 OpenAI messages 格式；
  2. 基本清洗、PII 检测/脱敏、精确去重、可选 SimHash 近似去重；
  3. 按 group（如来源/客户/工单）分组切分 train/val/test，避免同源泄漏；
  4. 输出 JSONL、统计报告 stats.json，可选输出 LLaMA-Factory 的 ShareGPT JSON；
  5. 不依赖任何第三方库，方便在数据不出域的机器上运行。

支持的输入行格式（任选其一）：
  {"messages":[{"role":"system","content":"..."},{"role":"user","content":"..."},{"role":"assistant","content":"..."}],"id":"...","group":"..."}
  {"system":"...","user":"...","assistant":"..."}           # 单轮
  {"prompt":"...","response":"..."}                          # 单轮
  {"instruction":"...","input":"...","output":"..."}         # Alpaca
  {"question":"...","answer":"..."}                          # 单轮 QA
  {"conversations":[{"from":"human","value":"..."},{"from":"gpt","value":"..."}]}  # ShareGPT

示例：
  python prepare_dataset.py --input raw.jsonl --out-dir out --pii redact --near-dedup --seed 42
  python prepare_dataset.py --input raw.jsonl --out-dir out --emit sharegpt
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, List, Optional, Tuple

VALID_ROLES = {"system", "user", "assistant", "tool"}

# ---------- PII 正则（保守检测，不保证覆盖全部场景；上线前请按业务法务要求复核） ----------
PII_PATTERNS: Dict[str, re.Pattern] = {
    "email": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "cn_mobile": re.compile(r"(?<!\d)(?:\+?86[-\s]?)?1[3-9]\d{9}(?!\d)"),
    "cn_id": re.compile(r"(?<!\d)[1-9]\d{5}(?:18|19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[\dXx](?!\d)"),
    "bank_card": re.compile(r"(?<!\d)(?:\d[ -]?){16,19}(?!\d)"),
    "ipv4": re.compile(r"(?<![\d.])(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)(?![\d.])"),
}
PII_REPLACEMENTS = {
    "email": "[EMAIL]", "cn_mobile": "[PHONE]", "cn_id": "[ID_CARD]",
    "bank_card": "[BANK_CARD]", "ipv4": "[IP]",
}


def norm_text(s: str) -> str:
    if not isinstance(s, str):
        s = str(s)
    # 使用 NFC 而非 NFKC：保留中文全角标点，避免把“，。；”等规范化成 ASCII
    s = unicodedata.normalize("NFC", s)
    s = s.replace("\u0000", "").replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def content_to_text(c: Any) -> str:
    """messages.content 可能是字符串或多模态 parts 列表；保留可读文本。"""
    if isinstance(c, str):
        return norm_text(c)
    if isinstance(c, list):
        parts = []
        for p in c:
            if isinstance(p, dict):
                if p.get("type") == "text":
                    parts.append(str(p.get("text", "")))
                elif "text" in p:
                    parts.append(str(p.get("text", "")))
            elif isinstance(p, str):
                parts.append(p)
        return norm_text("\n".join(parts))
    return norm_text(str(c))


def normalize_record(obj: Dict[str, Any], idx: int) -> Optional[Dict[str, Any]]:
    """把一条原始记录转成统一结构；失败返回 None。"""
    if not isinstance(obj, dict):
        return None
    rec_id = str(obj.get("id") or obj.get("uid") or f"row-{idx}")
    group = obj.get("group") or obj.get("source") or obj.get("domain") or "default"
    messages: List[Dict[str, str]] = []
    meta = {k: v for k, v in obj.items() if k not in ("messages", "conversations", "system", "user", "assistant", "prompt", "response", "instruction", "input", "output", "question", "answer", "id", "uid", "group", "source", "domain")}

    if isinstance(obj.get("messages"), list):
        for m in obj["messages"]:
            if isinstance(m, dict) and m.get("role") in VALID_ROLES:
                messages.append({"role": m["role"], "content": content_to_text(m.get("content", ""))})
    elif isinstance(obj.get("conversations"), list):
        for m in obj["conversations"]:
            if not isinstance(m, dict):
                continue
            role = m.get("from") or m.get("role")
            role_map = {"human": "user", "gpt": "assistant", "system": "system", "tool": "tool", "assistant": "assistant", "user": "user"}
            if role in role_map:
                messages.append({"role": role_map[role], "content": content_to_text(m.get("value", m.get("content", "")))})
    else:
        sys_p = obj.get("system")
        if isinstance(sys_p, str) and sys_p.strip():
            messages.append({"role": "system", "content": norm_text(sys_p)})
        if "prompt" in obj and "response" in obj:
            messages += [{"role": "user", "content": content_to_text(obj["prompt"])},
                         {"role": "assistant", "content": content_to_text(obj["response"])}]
        elif "instruction" in obj and "output" in obj:
            user = str(obj.get("instruction", ""))
            inp = str(obj.get("input", "") or "")
            if inp.strip():
                user = f"{user}\n\n{inp}".strip()
            messages += [{"role": "user", "content": norm_text(user)},
                         {"role": "assistant", "content": content_to_text(obj["output"])}]
        elif "question" in obj and "answer" in obj:
            messages += [{"role": "user", "content": content_to_text(obj["question"])},
                         {"role": "assistant", "content": content_to_text(obj["answer"])}]
        elif "user" in obj and "assistant" in obj:
            messages += [{"role": "user", "content": content_to_text(obj["user"])},
                         {"role": "assistant", "content": content_to_text(obj["assistant"])}]
    if not messages:
        return None
    # 清理空消息（system 空可去掉）
    messages = [m for m in messages if m["content"] or m["role"] == "assistant"]
    if not any(m["role"] == "user" for m in messages) or not any(m["role"] == "assistant" for m in messages):
        return None
    if any(not m["content"].strip() for m in messages):
        return None
    return {"id": rec_id, "group": str(group), "messages": messages, "meta": meta}


def apply_pii(text: str, mode: str, stats: Counter) -> str:
    if mode == "none":
        return text
    for name, pat in PII_PATTERNS.items():
        if name == "bank_card":
            # 银行卡：排除身份证/手机号已替换后的情况，且只处理 16-19 位数字串
            def repl_bank(m: re.Match) -> str:
                digits = re.sub(r"\D", "", m.group(0))
                if 16 <= len(digits) <= 19:
                    stats[name] += 1
                    return PII_REPLACEMENTS[name]
                return m.group(0)
            text = pat.sub(repl_bank, text)
        else:
            def repl(m: re.Match, _name: str = name) -> str:
                stats[_name] += 1
                return PII_REPLACEMENTS[_name] if mode == "redact" else m.group(0)
            text = pat.sub(repl, text)
    return text


def pii_scan(rec: Dict[str, Any], mode: str, stats: Counter) -> None:
    if mode == "none":
        return
    for m in rec["messages"]:
        m["content"] = apply_pii(m["content"], mode, stats)


def simhash64(text: str) -> int:
    """轻量 SimHash：中文按字+双字组合切分，英文数字按词；64 位。"""
    toks: List[str] = []
    for seg in re.findall(r"[\u4e00-\u9fff]+|[A-Za-z0-9_]+", text.lower()):
        if re.match(r"[\u4e00-\u9fff]", seg):
            toks.extend(list(seg))
            toks.extend([seg[i:i + 2] for i in range(max(0, len(seg) - 1))])
        else:
            toks.append(seg)
    if not toks:
        return 0
    vec = [0] * 64
    for t in toks:
        h = int(hashlib.blake2b(t.encode("utf-8"), digest_size=8).hexdigest(), 16)
        for i in range(64):
            vec[i] += 1 if (h >> i) & 1 else -1
    out = 0
    for i, v in enumerate(vec):
        if v >= 0:
            out |= (1 << i)
    return out


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def near_dup_filter(records: List[Dict[str, Any]], threshold: int = 3) -> Tuple[List[Dict[str, Any]], int]:
    """LSH 分 4 段，每段 16 bit，候选桶内比较 Hamming 距离。"""
    if threshold <= 0:
        return records, 0
    bands = 4
    mask = (1 << 16) - 1
    buckets: Dict[Tuple[int, int], List[int]] = defaultdict(list)
    kept: List[Dict[str, Any]] = []
    kept_hashes: List[int] = []
    removed = 0
    for rec in records:
        text = "\n".join(m["content"] for m in rec["messages"])
        h = simhash64(text)
        cand: set = set()
        for b in range(bands):
            key = (b, (h >> (b * 16)) & mask)
            cand.update(buckets.get(key, []))
        is_dup = any(hamming(h, kept_hashes[j]) <= threshold for j in cand)
        if is_dup:
            removed += 1
            continue
        j = len(kept_hashes)
        kept_hashes.append(h)
        kept.append(rec)
        for b in range(bands):
            buckets[(b, (h >> (b * 16)) & mask)].append(j)
    return kept, removed


def exact_dedup(records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], int]:
    seen = set()
    out = []
    removed = 0
    for rec in records:
        key = json.dumps([(m["role"], m["content"]) for m in rec["messages"]], ensure_ascii=False)
        h = hashlib.sha256(key.encode("utf-8")).hexdigest()
        if h in seen:
            removed += 1
            continue
        seen.add(h)
        out.append(rec)
    return out, removed


def split_by_group(records: List[Dict[str, Any]], ratios: Tuple[float, float, float], seed: int) -> Dict[str, List[Dict[str, Any]]]:
    groups = sorted({r["group"] for r in records})
    rng = random.Random(seed)
    rng.shuffle(groups)
    n = len(groups)
    # 至少 1 个验证/测试组（若组数足够）；否则按记录切分
    if n >= 3:
        n_test = max(1, int(round(n * ratios[2])))
        n_val = max(1, int(round(n * ratios[1])))
        if n_test + n_val >= n:
            n_val, n_test = 1, 1
        test_groups = set(groups[:n_test])
        val_groups = set(groups[n_test:n_test + n_val])
    else:
        test_groups, val_groups = set(), set()
    splits: Dict[str, List[Dict[str, Any]]] = {"train": [], "val": [], "test": []}
    for r in records:
        if r["group"] in test_groups:
            splits["test"].append(r)
        elif r["group"] in val_groups:
            splits["val"].append(r)
        else:
            splits["train"].append(r)
    # 若按组切分导致 train 为空或 val/test 为空，回退为记录级切分（记录警告）
    if not splits["train"] or (n < 3):
        shuffled = records[:]
        rng.shuffle(shuffled)
        total = len(shuffled)
        n_test = max(1, int(round(total * ratios[2]))) if total >= 10 else max(0, int(total * ratios[2]))
        n_val = max(1, int(round(total * ratios[1]))) if total >= 10 else max(0, int(total * ratios[1]))
        n_test = min(n_test, max(0, total - 2))
        n_val = min(n_val, max(0, total - n_test - 1))
        splits = {"test": shuffled[:n_test], "val": shuffled[n_test:n_test + n_val], "train": shuffled[n_test + n_val:]}
    return splits


def to_sharegpt(rec: Dict[str, Any]) -> Dict[str, Any]:
    role_map = {"system": "system", "user": "human", "assistant": "gpt", "tool": "observation"}
    return {"conversations": [{"from": role_map.get(m["role"], "human"), "value": m["content"]} for m in rec["messages"]],
            "id": rec["id"], "group": rec["group"]}


def write_jsonl(path: str, rows: Iterable[Dict[str, Any]]) -> int:
    n = 0
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="领域 SFT 数据预处理（归一化/脱敏/去重/切分）")
    ap.add_argument("--input", required=True, help="输入 JSONL 文件")
    ap.add_argument("--out-dir", required=True, help="输出目录")
    ap.add_argument("--pii", choices=["none", "flag", "redact"], default="redact", help="PII 处理：none/flag（仅统计）/redact（替换）")
    ap.add_argument("--near-dedup", action="store_true", help="启用 SimHash 近似去重（默认仅精确去重）")
    ap.add_argument("--simhash-threshold", type=int, default=3, help="SimHash Hamming 距离阈值（默认 3）")
    ap.add_argument("--ratios", type=float, nargs=3, default=(0.9, 0.05, 0.05), help="train val test 比例")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--min-chars", type=int, default=1, help="单条最短字符数（全部消息合计）")
    ap.add_argument("--max-chars", type=int, default=200000, help="单条最长字符数")
    ap.add_argument("--emit", choices=["messages", "sharegpt", "both"], default="messages", help="输出格式")
    args = ap.parse_args(argv)

    if abs(sum(args.ratios) - 1.0) > 1e-6:
        print("错误：--ratios 之和必须为 1", file=sys.stderr)
        return 2
    os.makedirs(args.out_dir, exist_ok=True)
    stats: Counter = Counter()
    raw_n = 0
    records: List[Dict[str, Any]] = []
    with open(args.input, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            raw_n += 1
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                stats["invalid_json"] += 1
                continue
            rec = normalize_record(obj, raw_n)
            if rec is None:
                stats["invalid_schema"] += 1
                continue
            n_chars = sum(len(m["content"]) for m in rec["messages"])
            if n_chars < args.min_chars or n_chars > args.max_chars:
                stats["too_short_or_long"] += 1
                continue
            pii_scan(rec, args.pii, stats)
            records.append(rec)

    stats["raw"] = raw_n
    stats["normalized"] = len(records)
    records, removed_exact = exact_dedup(records)
    stats["exact_duplicates_removed"] = removed_exact
    if args.near_dedup:
        records, removed_near = near_dup_filter(records, args.simhash_threshold)
        stats["near_duplicates_removed"] = removed_near
    stats["kept"] = len(records)
    if not records:
        print("错误：清洗后没有可用记录，请检查输入格式。", file=sys.stderr)
        return 1

    splits = split_by_group(records, tuple(args.ratios), args.seed)
    # 打乱每个 split
    rng = random.Random(args.seed)
    for k in splits:
        rng.shuffle(splits[k])
    counts = {}
    for split, rows in splits.items():
        n = write_jsonl(os.path.join(args.out_dir, f"{split}.jsonl"), rows)
        counts[split] = n
    if args.emit in ("sharegpt", "both"):
        for split in ("train", "val"):
            rows = [to_sharegpt(r) for r in splits[split]]
            with open(os.path.join(args.out_dir, f"{split}_sharegpt.json"), "w", encoding="utf-8") as f:
                json.dump(rows, f, ensure_ascii=False, indent=2)
    role_counts = Counter()
    group_counts = Counter()
    lens = []
    for r in records:
        group_counts[r["group"]] += 1
        lens.append(sum(len(m["content"]) for m in r["messages"]))
        for m in r["messages"]:
            role_counts[m["role"]] += 1
    report = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "input": os.path.abspath(args.input),
        "options": {"pii": args.pii, "near_dedup": args.near_dedup, "simhash_threshold": args.simhash_threshold,
                    "ratios": args.ratios, "seed": args.seed, "min_chars": args.min_chars, "max_chars": args.max_chars},
        "counts": {"raw": raw_n, **dict(stats), "splits": counts},
        "pii_hits": {k: v for k, v in stats.items() if k in PII_PATTERNS},
        "roles": dict(role_counts),
        "groups": {"num": len(group_counts), "top": group_counts.most_common(10)},
        "chars": {"total": sum(lens), "min": min(lens), "max": max(lens), "avg": round(sum(lens) / len(lens), 1)},
        "warnings": [
            "PII 正则为启发式，不能替代法务/合规审查；flag 模式仅统计不脱敏。",
            "切分优先按 group 分组；group 数量不足时会回退为随机记录切分，可能造成同源泄漏。",
        ],
    }
    with open(os.path.join(args.out_dir, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(json.dumps(report["counts"], ensure_ascii=False, indent=2))
    print(f"输出目录：{os.path.abspath(args.out_dir)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
