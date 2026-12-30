#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""对 OpenAI 兼容接口（llama.cpp / Ollama / vLLM / 云端 API）做领域金集评测（纯标准库）。

特性：
  - 支持 messages / prompt / question 三种输入；支持 must_include、keywords、json_required、reference；
  - 统计通过率、精确匹配、包含参考、关键词召回、JSON 合法率、延迟分位数、token 速度；
  - 通过率 95% bootstrap 置信区间；按 category 分组统计；
  - 可选 LLM-as-judge（1-5 分，需单独配置 judge 端点）；
  - 输出逐样本 results.jsonl、report.json、report.md。

示例：
  python eval_openai.py --gold samples/gold_domain.jsonl --base-url http://127.0.0.1:8080/v1 ^
      --model qwen3.5-4b --output-dir eval_out --temperature 0 --max-tokens 512
  python eval_openai.py --gold samples/gold_domain.jsonl --base-url http://127.0.0.1:8080/v1 ^
      --model qwen3.5-4b --output-dir eval_out --judge --judge-base-url http://127.0.0.1:8080/v1 --judge-model qwen3.5-9b

金集 JSONL 示例：
  {"id":"g001","category":"overtemp","system":"...","question":"...","answer":"...",
   "must_include":["冷却","润滑油"],"keywords":["散热"],"json_required":false}
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import random
import re
import statistics
import sys
import time
import unicodedata
import urllib.request
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple


def norm(s: Any) -> str:
    s = unicodedata.normalize("NFC", "" if s is None else str(s))
    return re.sub(r"\s+", " ", s).strip().casefold()


def strip_code_fence(text: str) -> str:
    t = text.strip()
    m = re.match(r"^```(?:json)?\s*\n?(.*?)\n?```$", t, re.S | re.I)
    return m.group(1).strip() if m else t


def extract_json(text: str) -> Any:
    """从模型输出中尽量解析 JSON；失败返回 None。"""
    t = strip_code_fence(text)
    try:
        return json.loads(t)
    except Exception:
        pass
    # 扫描第一个 { 或 [，使用 raw_decode 容忍前后解释文字
    dec = json.JSONDecoder()
    for i, ch in enumerate(t):
        if ch in "{[":
            try:
                obj, _ = dec.raw_decode(t[i:])
                return obj
            except Exception:
                continue
    return None


def call_chat(base_url: str, api_key: str, model: str, messages: List[Dict[str, Any]],
              temperature: float, top_p: float, max_tokens: int, timeout: int,
              extra_body: Optional[Dict[str, Any]] = None, seed: Optional[int] = None) -> Dict[str, Any]:
    url = base_url.rstrip("/") + "/chat/completions"
    payload: Dict[str, Any] = {
        "model": model, "messages": messages, "temperature": temperature,
        "top_p": top_p, "max_tokens": max_tokens, "stream": False,
    }
    if seed is not None:
        payload["seed"] = seed
    if extra_body:
        payload.update(extra_body)
    req = urllib.request.Request(
        url, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 **({"Authorization": f"Bearer {api_key}"} if api_key else {})},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


def extract_content(resp: Dict[str, Any]) -> Tuple[str, str, str, Dict[str, Any]]:
    choices = resp.get("choices") or []
    if not choices:
        raise ValueError(f"响应缺少 choices：{str(resp)[:300]}")
    msg = choices[0].get("message") or {}
    content = msg.get("content")
    if isinstance(content, list):
        content = "\n".join(str(p.get("text", "")) for p in content if isinstance(p, dict))
    if not isinstance(content, str):
        content = "" if content is None else str(content)
    reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
    return content, str(reasoning), str(choices[0].get("finish_reason") or ""), (resp.get("usage") or {})


def load_gold(path: str) -> List[Dict[str, Any]]:
    rows = []
    with open(path, "r", encoding="utf-8-sig") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                raise SystemExit(f"金集第 {i} 行 JSON 解析失败：{e}")
            rid = str(obj.get("id") or f"g-{i}")
            if isinstance(obj.get("messages"), list):
                msgs = [dict(m) for m in obj["messages"]]
            else:
                msgs = []
                if obj.get("system"):
                    msgs.append({"role": "system", "content": str(obj["system"])})
                q = obj.get("question", obj.get("prompt", obj.get("user")))
                if q is None:
                    raise SystemExit(f"金集第 {i} 行缺少 question/prompt/messages")
                msgs.append({"role": "user", "content": str(q)})
            rows.append({
                "id": rid, "messages": msgs,
                "reference": obj.get("reference", obj.get("answer", obj.get("expected"))),
                "must_include": list(obj.get("must_include") or []),
                "keywords": list(obj.get("keywords") or []),
                "json_required": bool(obj.get("json_required", False)),
                "category": str(obj.get("category") or "default"),
                "weight": float(obj.get("weight", 1.0)),
                "meta": obj.get("meta") or {},
            })
    return rows


def score_sample(sample: Dict[str, Any], content: str) -> Dict[str, Any]:
    n_content = norm(content)
    missing = [x for x in sample["must_include"] if norm(x) not in n_content]
    kw_hits = [x for x in sample["keywords"] if norm(x) in n_content]
    kw_recall = (len(kw_hits) / len(sample["keywords"])) if sample["keywords"] else None
    json_valid: Optional[bool] = None
    json_obj = None
    if sample["json_required"]:
        json_obj = extract_json(content)
        json_valid = json_obj is not None
    exact: Optional[bool] = None
    contains_ref: Optional[bool] = None
    if sample["reference"] is not None:
        ref = norm(sample["reference"])
        exact = (n_content == ref)
        contains_ref = (ref in n_content) if ref else None
    if sample["must_include"] or sample["json_required"]:
        passed = (not missing) and (json_valid is not False)
    elif sample["keywords"]:
        passed = len(kw_hits) > 0
    elif sample["reference"] is not None:
        passed = bool(exact or contains_ref)
    else:
        passed = bool(content.strip())
    return {
        "passed": passed, "missing": missing, "keyword_recall": kw_recall,
        "json_valid": json_valid, "json_obj": json_obj, "exact": exact,
        "contains_ref": contains_ref,
    }


def bootstrap_ci(values: List[bool], n_boot: int = 2000, seed: int = 42, alpha: float = 0.05) -> Optional[List[float]]:
    if not values:
        return None
    rng = random.Random(seed)
    n = len(values)
    stats = []
    for _ in range(n_boot):
        s = sum(1 for _ in range(n) if values[rng.randrange(n)])
        stats.append(s / n)
    stats.sort()
    lo = stats[int((alpha / 2) * n_boot)]
    hi = stats[min(n_boot - 1, int((1 - alpha / 2) * n_boot))]
    return [round(lo, 4), round(hi, 4)]


def percentile(values: List[float], q: float) -> Optional[float]:
    if not values:
        return None
    vals = sorted(values)
    k = (len(vals) - 1) * q
    f = int(k)
    c = min(f + 1, len(vals) - 1)
    return vals[f] + (vals[c] - vals[f]) * (k - f)


def make_judge_messages(sample: Dict[str, Any], content: str) -> List[Dict[str, str]]:
    question = "\n".join(f"[{m['role']}] {m['content']}" for m in sample["messages"])
    ref = sample["reference"] or "（无参考答案，按领域正确性、完整性与可执行性评分）"
    return [
        {"role": "system", "content": "你是严格的领域评测裁判。只输出一个 JSON 对象，不要输出其他文字。"},
        {"role": "user", "content": (
            "请根据问题、参考答案与候选回答，从正确性、完整性、可执行性、安全性四方面评分（1-5 分，5 最好）。\n"
            "评分标准：5=完全正确且可直接执行；4=基本正确仅有小瑕疵；3=部分正确但需人工修正；2=存在明显错误；1=错误或有害。\n"
            f"问题：\n{question}\n\n参考答案：\n{ref}\n\n候选回答：\n{content}\n\n"
            '输出格式：{"score": 1到5的整数, "reason": "不超过60字的原因"}'
        )},
    ]


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="OpenAI 兼容接口领域金集评测")
    ap.add_argument("--gold", required=True)
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--api-key-env", default="EVAL_API_KEY", help="保存 API Key 的环境变量名；本地服务可忽略")
    ap.add_argument("--output-dir", default="eval_out")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--top-p", type=float, default=0.9)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--concurrency", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--extra-body", default="", help='附加请求体 JSON，如 \'{"chat_template_kwargs":{"enable_thinking":false}}\'')
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--judge", action="store_true", help="启用 LLM-as-judge")
    ap.add_argument("--judge-base-url", default="")
    ap.add_argument("--judge-model", default="")
    ap.add_argument("--judge-api-key-env", default="JUDGE_API_KEY")
    ap.add_argument("--judge-max-tokens", type=int, default=256)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args(argv)

    if args.judge and (not args.judge_base_url or not args.judge_model):
        print("错误：启用 --judge 时必须提供 --judge-base-url 与 --judge-model", file=sys.stderr)
        return 2
    gold = load_gold(args.gold)
    if args.limit > 0:
        gold = gold[:args.limit]
    if not gold:
        print("错误：金集为空", file=sys.stderr)
        return 2
    os.makedirs(args.output_dir, exist_ok=True)
    extra = json.loads(args.extra_body) if args.extra_body else None
    api_key = os.environ.get(args.api_key_env, "")
    judge_key = os.environ.get(args.judge_api_key_env, "")

    def run_one(idx: int, sample: Dict[str, Any]) -> Dict[str, Any]:
        last_err = ""
        for attempt in range(args.retries + 1):
            t0 = time.time()
            try:
                resp = call_chat(args.base_url, api_key, args.model, sample["messages"], args.temperature,
                                 args.top_p, args.max_tokens, args.timeout, extra, args.seed)
                latency_ms = (time.time() - t0) * 1000
                content, reasoning, finish, usage = extract_content(resp)
                sc = score_sample(sample, content)
                judge_score, judge_reason, judge_err = None, "", ""
                if args.judge:
                    try:
                        jr = call_chat(args.judge_base_url, judge_key, args.judge_model,
                                       make_judge_messages(sample, content), 0.0, 0.9,
                                       args.judge_max_tokens, args.timeout, None, args.seed)
                        jc, _, _, _ = extract_content(jr)
                        jo = extract_json(jc)
                        if isinstance(jo, dict) and "score" in jo:
                            judge_score = float(jo["score"])
                            judge_reason = str(jo.get("reason", ""))[:300]
                        else:
                            judge_err = f"裁判输出无法解析：{jc[:120]}"
                    except Exception as e:
                        judge_err = f"{type(e).__name__}: {e}"
                return {
                    "id": sample["id"], "category": sample["category"], "weight": sample["weight"],
                    "messages": sample["messages"], "content": content, "reasoning_content": reasoning,
                    "finish_reason": finish, "usage": usage, "latency_ms": round(latency_ms, 1),
                    "error": "", **sc,
                    "judge_score": judge_score, "judge_reason": judge_reason, "judge_error": judge_err,
                }
            except Exception as e:
                last_err = f"{type(e).__name__}: {e}"
                if attempt < args.retries:
                    time.sleep(min(20.0, 2 ** attempt + random.uniform(0, 0.3)))
        return {"id": sample["id"], "category": sample["category"], "weight": sample["weight"],
                "messages": sample["messages"], "content": "", "error": last_err, "passed": False,
                "missing": sample["must_include"], "keyword_recall": None, "json_valid": None,
                "exact": None, "contains_ref": None, "latency_ms": None, "usage": {},
                "judge_score": None, "judge_reason": "", "judge_error": ""}

    print(f"评测 {len(gold)} 条；模型 {args.model}；端点 {args.base_url}；并发 {args.concurrency}")
    results: List[Dict[str, Any]] = []
    with cf.ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as pool:
        futs = {pool.submit(run_one, i, s): s for i, s in enumerate(gold)}
        done = 0
        for fut in cf.as_completed(futs):
            results.append(fut.result())
            done += 1
            if done % 10 == 0 or done == len(gold):
                print(f"进度 {done}/{len(gold)}")
    results.sort(key=lambda r: [s["id"] for s in gold].index(r["id"]))

    ok = [r for r in results if not r.get("error")]
    errs = [r for r in results if r.get("error")]
    n = len(results)
    passed = [bool(r.get("passed")) for r in results]
    pass_rate = sum(passed) / n if n else 0.0
    exact_vals = [r["exact"] for r in ok if r.get("exact") is not None]
    contains_vals = [r["contains_ref"] for r in ok if r.get("contains_ref") is not None]
    kw_vals = [r["keyword_recall"] for r in ok if r.get("keyword_recall") is not None]
    json_vals = [r["json_valid"] for r in ok if r.get("json_valid") is not None]
    lat = [r["latency_ms"] for r in ok if r.get("latency_ms") is not None]
    comp_tokens = [(r.get("usage") or {}).get("completion_tokens") for r in ok]
    comp_tokens = [x for x in comp_tokens if isinstance(x, (int, float))]
    tps = [r["usage"].get("completion_tokens", 0) / (r["latency_ms"] / 1000) for r in ok
           if r.get("latency_ms") and isinstance((r.get("usage") or {}).get("completion_tokens"), (int, float))]
    judge_vals = [r["judge_score"] for r in ok if r.get("judge_score") is not None]

    by_cat: Dict[str, Dict[str, Any]] = {}
    for cat, grp in defaultdict(list, ((c, [r for r in results if r["category"] == c]) for c in {r["category"] for r in results})).items():
        by_cat[cat] = {
            "n": len(grp), "pass_rate": round(sum(1 for r in grp if r.get("passed")) / len(grp), 4),
            "avg_latency_ms": round(statistics.mean([r["latency_ms"] for r in grp if r.get("latency_ms") is not None]), 1) if any(r.get("latency_ms") is not None for r in grp) else None,
        }
    summary = {
        "model": args.model, "base_url": args.base_url, "gold": os.path.abspath(args.gold),
        "n": n, "errors": len(errs),
        "pass_rate": round(pass_rate, 4), "pass_rate_ci95": bootstrap_ci(passed),
        "exact_rate": round(sum(1 for x in exact_vals if x) / len(exact_vals), 4) if exact_vals else None,
        "contains_ref_rate": round(sum(1 for x in contains_vals if x) / len(contains_vals), 4) if contains_vals else None,
        "avg_keyword_recall": round(statistics.mean(kw_vals), 4) if kw_vals else None,
        "json_valid_rate": round(sum(1 for x in json_vals if x) / len(json_vals), 4) if json_vals else None,
        "latency_ms": {"mean": round(statistics.mean(lat), 1) if lat else None,
                       "p50": round(percentile(lat, 0.5), 1) if lat else None,
                       "p95": round(percentile(lat, 0.95), 1) if lat else None},
        "completion_tokens_mean": round(statistics.mean(comp_tokens), 1) if comp_tokens else None,
        "end_to_end_tokens_per_s_mean": round(statistics.mean(tps), 2) if tps else None,
        "judge": {"n": len(judge_vals), "mean_score": round(statistics.mean(judge_vals), 3) if judge_vals else None,
                  "pass_rate_score_ge_4": round(sum(1 for x in judge_vals if x >= 4) / len(judge_vals), 4) if judge_vals else None} if args.judge else None,
        "by_category": by_cat,
        "config": {"temperature": args.temperature, "top_p": args.top_p, "max_tokens": args.max_tokens,
                   "extra_body": extra, "seed": args.seed, "judge": args.judge},
    }
    # 输出
    with open(os.path.join(args.output_dir, "results.jsonl"), "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(os.path.join(args.output_dir, "report.json"), "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "results": results}, f, ensure_ascii=False, indent=2)
    lines = [f"# 领域评测报告：{args.model}", "", f"- 金集：`{args.gold}`（{n} 条，错误 {len(errs)} 条）",
             f"- 端点：`{args.base_url}`", f"- 通过率：**{pass_rate:.1%}**（95% CI {summary['pass_rate_ci95']}）",
             f"- 精确匹配：{summary['exact_rate']}；包含参考：{summary['contains_ref_rate']}；关键词召回：{summary['avg_keyword_recall']}；JSON 合法率：{summary['json_valid_rate']}",
             f"- 延迟 ms：mean {summary['latency_ms']['mean']} / p50 {summary['latency_ms']['p50']} / p95 {summary['latency_ms']['p95']}",
             f"- 平均 completion tokens：{summary['completion_tokens_mean']}；端到端 tok/s（含网络/排队）：{summary['end_to_end_tokens_per_s_mean']}"]
    if args.judge:
        lines.append(f"- LLM-as-judge：n={summary['judge']['n']}，均分 {summary['judge']['mean_score']}，≥4 分比例 {summary['judge']['pass_rate_score_ge_4']}")
    lines += ["", "## 分类统计", "", "| 类别 | 条数 | 通过率 | 平均延迟 ms |", "| --- | --- | --- | --- |"]
    for cat, v in sorted(by_cat.items()):
        lines.append(f"| {cat} | {v['n']} | {v['pass_rate']:.1%} | {v['avg_latency_ms']} |")
    lines += ["", "## 未通过样本（最多列 20 条）", ""]
    fails = [r for r in results if not r.get("passed")]
    for r in fails[:20]:
        q = next((m["content"] for m in r["messages"] if m["role"] == "user"), "")
        lines.append(f"- **{r['id']}**（{r['category']}）：{q[:80]}")
        if r.get("error"):
            lines.append(f"  - 错误：{r['error']}")
        else:
            lines.append(f"  - 缺失必含项：{r.get('missing')}；JSON 合法：{r.get('json_valid')}；回答：{r['content'][:160].replace(chr(10), ' ')}")
    lines += ["", "> 说明：关键词/必含项为字符串匹配，可能被同义表达绕过；LLM-as-judge 有偏差，关键决策请结合人工盲评。", ""]
    with open(os.path.join(args.output_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines[:14]))
    print(f"\n输出目录：{os.path.abspath(args.output_dir)}")
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
