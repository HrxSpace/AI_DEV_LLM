#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OpenAI 兼容接口的流式延迟/吞吐基准（纯标准库）。

测量：
  - 首 token 延迟 TTFT（ms）：请求发出到第一个非空 content delta；
  - 总延迟（ms）、decode 阶段耗时、输出 token 数、decode tok/s；
  - 多次运行的 mean / p50 / p95 / min / max；
  - 若服务端返回 usage 或 llama.cpp timings，则优先使用其中的 token 数。

示例：
  python benchmark_endpoint.py --base-url http://127.0.0.1:8080/v1 --model qwen3.5-4b ^
      --prompts prompts.jsonl --runs 3 --max-tokens 128 --output bench.json
  python benchmark_endpoint.py --base-url http://127.0.0.1:8080/v1 --model qwen3.5-4b --runs 1 --mock-ok
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_PROMPTS = [
    "请用三句话说明螺杆空压机排气温度过高的常见原因。",
    "请列出更换空气滤芯的 5 个标准步骤，并提示安全注意事项。",
    "请把以下故障现象归类并给出排查顺序：机组启动后立即跳闸，面板显示过流报警。",
]


def load_prompts(path: Optional[str]) -> List[str]:
    if not path:
        return DEFAULT_PROMPTS
    prompts = []
    with open(path, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                prompts.append(line)
                continue
            if isinstance(obj, str):
                prompts.append(obj)
            elif isinstance(obj.get("messages"), list):
                prompts.append(obj["messages"])
            else:
                prompts.append(str(obj.get("prompt") or obj.get("question") or obj.get("user") or ""))
    return [p for p in prompts if p]


def percentile(vals: List[float], q: float) -> Optional[float]:
    if not vals:
        return None
    s = sorted(vals)
    k = (len(s) - 1) * q
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)


def run_stream(base_url: str, api_key: str, model: str, prompt: Any, max_tokens: int,
               timeout: int, temperature: float, extra: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    msgs = prompt if isinstance(prompt, list) else [{"role": "user", "content": str(prompt)}]
    payload: Dict[str, Any] = {"model": model, "messages": msgs, "temperature": temperature,
                               "max_tokens": max_tokens, "stream": True}
    if extra:
        payload.update(extra)
    url = base_url.rstrip("/") + "/chat/completions"
    req = urllib.request.Request(url, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "Accept": "text/event-stream",
                                          **({"Authorization": f"Bearer {api_key}"} if api_key else {})}, method="POST")
    t0 = time.perf_counter()
    ttft = None
    chunks = 0
    text_parts: List[str] = []
    finish = ""
    usage: Dict[str, Any] = {}
    timings: Dict[str, Any] = {}
    with urllib.request.urlopen(req, timeout=timeout) as r:
        for raw in r:
            line = raw.decode("utf-8", errors="replace").strip()
            if not line or line.startswith(":"):
                continue
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                obj = json.loads(data)
            except json.JSONDecodeError:
                continue
            if obj.get("usage"):
                usage = obj["usage"]
            if obj.get("timings"):
                timings = obj["timings"]
            for ch in obj.get("choices") or []:
                delta = ch.get("delta") or {}
                piece = delta.get("content")
                if piece:
                    if ttft is None:
                        ttft = (time.perf_counter() - t0) * 1000
                    chunks += 1
                    text_parts.append(str(piece))
                if ch.get("finish_reason"):
                    finish = str(ch["finish_reason"])
    total_ms = (time.perf_counter() - t0) * 1000
    text = "".join(text_parts)
    # token 数优先级：timings.predicted_n > usage.completion_tokens > 近似（中文按 1.5 字/token，英文按 4 字符/token）
    if isinstance(timings.get("predicted_n"), (int, float)):
        out_tokens = int(timings["predicted_n"]); token_source = "timings.predicted_n"
    elif isinstance(usage.get("completion_tokens"), (int, float)):
        out_tokens = int(usage["completion_tokens"]); token_source = "usage.completion_tokens"
    else:
        cjk = sum(1 for c in text if "\u4e00" <= c <= "\u9fff")
        out_tokens = max(1, int(cjk / 1.5 + (len(text) - cjk) / 4)); token_source = "approx"
    decode_ms = max(1.0, total_ms - (ttft or 0.0))
    return {
        "ok": True, "ttft_ms": round(ttft, 2) if ttft is not None else None, "total_ms": round(total_ms, 2),
        "decode_ms": round(decode_ms, 2), "out_tokens": out_tokens, "token_source": token_source,
        "decode_tps": round(out_tokens / (decode_ms / 1000), 2) if out_tokens else None,
        "chunks": chunks, "finish_reason": finish, "chars": len(text),
        "prompt_tokens": usage.get("prompt_tokens") if isinstance(usage, dict) else None,
        "timings": timings or None, "preview": text[:80],
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="OpenAI 兼容接口流式延迟/吞吐基准")
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--prompts", default="", help="JSONL：每行字符串、{prompt} 或 {messages}")
    ap.add_argument("--runs", type=int, default=3, help="每个 prompt 重复次数")
    ap.add_argument("--max-tokens", type=int, default=128)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--api-key-env", default="EVAL_API_KEY")
    ap.add_argument("--extra-body", default="")
    ap.add_argument("--output", default="bench.json")
    args = ap.parse_args(argv)

    prompts = load_prompts(args.prompts)
    extra = json.loads(args.extra_body) if args.extra_body else None
    api_key = os.environ.get(args.api_key_env, "")
    runs: List[Dict[str, Any]] = []
    print(f"基准：{len(prompts)} 个 prompt × {args.runs} 次；max_tokens={args.max_tokens}；端点 {args.base_url}")
    for pi, p in enumerate(prompts):
        for ri in range(args.runs):
            try:
                r = run_stream(args.base_url, api_key, args.model, p, args.max_tokens, args.timeout, args.temperature, extra)
                r.update({"prompt_index": pi, "run": ri})
            except Exception as e:
                r = {"ok": False, "error": f"{type(e).__name__}: {e}", "prompt_index": pi, "run": ri,
                     "ttft_ms": None, "total_ms": None, "decode_ms": None, "out_tokens": 0, "decode_tps": None}
            runs.append(r)
            print(f"  prompt {pi+1}/{len(prompts)} run {ri+1}/{args.runs}: "
                  f"{'OK' if r['ok'] else 'FAIL'} ttft={r.get('ttft_ms')}ms total={r.get('total_ms')}ms "
                  f"tok={r.get('out_tokens')} tok/s={r.get('decode_tps')}")
    ok = [r for r in runs if r.get("ok")]
    ttfts = [r["ttft_ms"] for r in ok if r.get("ttft_ms") is not None]
    totals = [r["total_ms"] for r in ok if r.get("total_ms") is not None]
    tps = [r["decode_tps"] for r in ok if r.get("decode_tps") is not None]
    summary = {
        "model": args.model, "base_url": args.base_url, "prompts": len(prompts), "runs_per_prompt": args.runs,
        "ok": len(ok), "failed": len(runs) - len(ok),
        "ttft_ms": {"mean": round(statistics.mean(ttfts), 2) if ttfts else None, "p50": round(percentile(ttfts, 0.5), 2) if ttfts else None, "p95": round(percentile(ttfts, 0.95), 2) if ttfts else None, "min": round(min(ttfts), 2) if ttfts else None, "max": round(max(ttfts), 2) if ttfts else None},
        "total_ms": {"mean": round(statistics.mean(totals), 2) if totals else None, "p50": round(percentile(totals, 0.5), 2) if totals else None, "p95": round(percentile(totals, 0.95), 2) if totals else None},
        "decode_tps": {"mean": round(statistics.mean(tps), 2) if tps else None, "p50": round(percentile(tps, 0.5), 2) if tps else None, "p95": round(percentile(tps, 0.95), 2) if tps else None},
        "config": {"max_tokens": args.max_tokens, "temperature": args.temperature, "extra_body": extra},
        "note": "TTFT 与 tok/s 受网络、并发、prompt 长度、服务端批处理影响；必须报告测试条件并多次测量。",
    }
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "runs": runs}, f, ensure_ascii=False, indent=2)
    md = os.path.splitext(args.output)[0] + ".md"
    with open(md, "w", encoding="utf-8") as f:
        f.write(f"# 端到端基准报告：{args.model}\n\n")
        f.write(f"- 端点：`{args.base_url}`；prompt {len(prompts)} 个 × {args.runs} 次；成功 {len(ok)}，失败 {len(runs)-len(ok)}\n")
        f.write(f"- TTFT ms：mean {summary['ttft_ms']['mean']} / p50 {summary['ttft_ms']['p50']} / p95 {summary['ttft_ms']['p95']}\n")
        f.write(f"- 总延迟 ms：mean {summary['total_ms']['mean']} / p50 {summary['total_ms']['p50']} / p95 {summary['total_ms']['p95']}\n")
        f.write(f"- decode tok/s：mean {summary['decode_tps']['mean']} / p50 {summary['decode_tps']['p50']} / p95 {summary['decode_tps']['p95']}\n")
        f.write("\n> 说明：TTFT 为请求发出到首个非空 content delta；tok/s 使用服务端 usage/timings，缺失时为近似估算。\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"输出：{os.path.abspath(args.output)} / {os.path.abspath(md)}")
    return 0 if len(ok) == len(runs) else 1


if __name__ == "__main__":
    raise SystemExit(main())
