#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用 OpenAI 兼容的教师模型 API 批量生成蒸馏数据（纯标准库）。

适用：DeepSeek / Qwen 等提供 OpenAI 兼容接口的云端或本地教师模型（vLLM、SGLang、llama-server 等）。
特性：
  - 并发请求、指数退避重试、超时控制、断点续跑（--resume）；
  - 输出含教师回复、推理内容（如 reasoning_content）、token 用量、耗时；
  - --dry-run 不访问网络，用于验证数据流；
  - API Key 只从环境变量读取（默认 TEACHER_API_KEY），不会写入输出或日志。

输入 JSONL（任选其一）：
  {"id":"p1","messages":[{"role":"system","content":"..."},{"role":"user","content":"..."}]}
  {"id":"p2","prompt":"..."}  或  {"id":"p3","question":"..."}

输出 JSONL：
  {"id":"p1","messages":[...输入..., {"role":"assistant","content":"教师回复"}],
   "teacher":"model","reasoning_content":"...","finish_reason":"stop","usage":{...},
   "latency_ms":1234,"source_meta":{...}}

示例：
  set TEACHER_API_KEY=sk-xxx
  python generate_distill_data.py --input prompts.jsonl --output raw_distill.jsonl ^
      --base-url https://api.deepseek.com/v1 --model deepseek-chat --concurrency 8 --resume
  python generate_distill_data.py --input prompts.jsonl --output raw_distill.jsonl --dry-run
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import random
import sys
import threading
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple


def load_prompts(path: str) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8-sig") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                raise SystemExit(f"第 {i} 行不是合法 JSON：{e}")
            rid = str(obj.get("id") or f"row-{i}")
            if isinstance(obj.get("messages"), list):
                msgs = [{"role": m["role"], "content": m["content"]} for m in obj["messages"] if m.get("role") in ("system", "user", "assistant")]
            elif isinstance(obj.get("conversations"), list):
                role_map = {"human": "user", "gpt": "assistant", "system": "system", "user": "user", "assistant": "assistant"}
                msgs = [{"role": role_map[m["from"]], "content": m["value"]} for m in obj["conversations"]
                        if isinstance(m, dict) and m.get("from") in role_map]
            elif "prompt" in obj:
                msgs = [{"role": "user", "content": str(obj["prompt"])}]
            elif "question" in obj:
                msgs = [{"role": "user", "content": str(obj["question"])}]
            elif "instruction" in obj:
                text = str(obj["instruction"])
                if obj.get("input"):
                    text = f"{text}\n\n{obj['input']}"
                msgs = [{"role": "user", "content": text}]
            elif "user" in obj:
                msgs = []
                if obj.get("system"):
                    msgs.append({"role": "system", "content": str(obj["system"])})
                msgs.append({"role": "user", "content": str(obj["user"])})
            else:
                raise SystemExit(f"第 {i} 行缺少 messages/conversations/prompt/question/instruction/user 字段")
            # 提示词必须以 user 结尾：若输入是完整 SFT 样本（末尾为 assistant），自动截掉末尾 assistant，保留历史上下文
            while msgs and msgs[-1]["role"] == "assistant":
                msgs.pop()
            if not any(m["role"] == "user" for m in msgs):
                raise SystemExit(f"第 {i} 行没有 user 消息（或截断后为空）")
            rows.append({"id": rid, "messages": msgs, "meta": obj.get("meta") or {k: v for k, v in obj.items() if k not in ("id", "messages", "prompt", "question")}})
    return rows


def extract_content(resp: Dict[str, Any]) -> Tuple[str, str, str, Dict[str, Any]]:
    choices = resp.get("choices") or []
    if not choices:
        raise ValueError(f"响应缺少 choices：{json.dumps(resp, ensure_ascii=False)[:500]}")
    msg = choices[0].get("message") or {}
    content = msg.get("content")
    if isinstance(content, list):
        content = "\n".join(str(p.get("text", "")) for p in content if isinstance(p, dict))
    if not isinstance(content, str):
        content = "" if content is None else str(content)
    reasoning = msg.get("reasoning_content") or msg.get("reasoning") or ""
    finish = choices[0].get("finish_reason") or ""
    return content, str(reasoning), str(finish), (resp.get("usage") or {})


def chat_completion(base_url: str, api_key: str, model: str, messages: List[Dict[str, Any]],
                    temperature: float, top_p: float, max_tokens: int, timeout: int,
                    extra_body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    url = base_url.rstrip("/") + "/chat/completions"
    payload: Dict[str, Any] = {
        "model": model, "messages": messages, "temperature": temperature,
        "top_p": top_p, "max_tokens": max_tokens, "stream": False,
    }
    if extra_body:
        payload.update(extra_body)
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read().decode("utf-8", errors="replace")
    return json.loads(body)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="OpenAI 兼容教师模型批量生成蒸馏数据")
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--base-url", default="https://api.deepseek.com/v1")
    ap.add_argument("--model", default="deepseek-chat")
    ap.add_argument("--api-key-env", default="TEACHER_API_KEY", help="保存 API Key 的环境变量名")
    ap.add_argument("--temperature", type=float, default=0.6)
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--max-tokens", type=int, default=2048)
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--resume", action="store_true", help="跳过输出文件中已有 id，并追加写入")
    ap.add_argument("--limit", type=int, default=0, help="仅处理前 N 条（0 表示全部）")
    ap.add_argument("--extra-body", default="", help='附加请求体 JSON，如 \'{"reasoning_effort":"high"}\'')
    ap.add_argument("--system-prompt", default="", help="可选：替换/添加 system 提示词（对所有样本生效）")
    ap.add_argument("--dry-run", action="store_true", help="不调用网络，生成模拟回复用于验证流程")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args(argv)

    prompts = load_prompts(args.input)
    if args.limit > 0:
        prompts = prompts[:args.limit]
    existing_ids = set()
    if args.resume and os.path.exists(args.output):
        with open(args.output, "r", encoding="utf-8-sig") as f:
            for line in f:
                try:
                    existing_ids.add(str(json.loads(line).get("id")))
                except Exception:
                    continue
    todo = [p for p in prompts if p["id"] not in existing_ids]
    if not todo:
        print(f"没有待处理样本（已有 {len(existing_ids)} 条）。")
        return 0
    extra = json.loads(args.extra_body) if args.extra_body else None
    api_key = os.environ.get(args.api_key_env, "") if not args.dry_run else ""
    if not args.dry_run and not api_key:
        print(f"错误：环境变量 {args.api_key_env} 未设置。若教师端无需鉴权（如本地 vLLM），可设为任意非空值。", file=sys.stderr)
        return 2

    write_lock = threading.Lock()
    stats = {"ok": 0, "failed": 0}
    failed_path = args.output + ".failed.jsonl"

    def build_messages(p: Dict[str, Any]) -> List[Dict[str, Any]]:
        msgs = [dict(m) for m in p["messages"]]
        if args.system_prompt:
            if msgs and msgs[0]["role"] == "system":
                msgs[0]["content"] = args.system_prompt
            else:
                msgs.insert(0, {"role": "system", "content": args.system_prompt})
        return msgs

    def process(p: Dict[str, Any]) -> Tuple[Dict[str, Any], Optional[str]]:
        msgs = build_messages(p)
        last_err = ""
        for attempt in range(args.retries + 1):
            t0 = time.time()
            try:
                if args.dry_run:
                    time.sleep(random.uniform(0.01, 0.05))
                    user_text = next((m["content"] for m in reversed(msgs) if m["role"] == "user"), "")
                    content = f"[DRY-RUN] 针对“{user_text[:40]}”的模拟教师回复。"
                    reasoning = "这是 dry-run 推理内容，用于验证数据格式。"
                    finish = "stop"
                    usage = {"prompt_tokens": len(user_text), "completion_tokens": len(content), "total_tokens": len(user_text) + len(content)}
                else:
                    resp = chat_completion(args.base_url, api_key, args.model, msgs, args.temperature,
                                           args.top_p, args.max_tokens, args.timeout, extra)
                    content, reasoning, finish, usage = extract_content(resp)
                if not content.strip():
                    raise ValueError(f"教师返回空内容（finish_reason={finish}）")
                rec = {
                    "id": p["id"], "messages": msgs + [{"role": "assistant", "content": content}],
                    "teacher": args.model, "reasoning_content": reasoning, "finish_reason": finish,
                    "usage": usage, "latency_ms": round((time.time() - t0) * 1000, 1),
                    "source_meta": p.get("meta") or {},
                }
                return rec, None
            except Exception as e:  # 网络/限流/解析错误
                last_err = f"{type(e).__name__}: {e}"
                if attempt < args.retries:
                    time.sleep(min(30.0, (2 ** attempt) + random.uniform(0, 0.5)))
        return {"id": p["id"], "messages": msgs, "error": last_err, "teacher": args.model}, last_err

    print(f"待处理 {len(todo)} 条；并发 {args.concurrency}；输出 {os.path.abspath(args.output)}")
    with cf.ThreadPoolExecutor(max_workers=max(1, args.concurrency)) as pool, \
            open(args.output, "a", encoding="utf-8") as out, open(failed_path, "a", encoding="utf-8") as fout:
        futures = {pool.submit(process, p): p for p in todo}
        done = 0
        for fut in cf.as_completed(futures):
            rec, err = fut.result()
            done += 1
            with write_lock:
                if err:
                    fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    fout.flush()
                    stats["failed"] += 1
                else:
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    out.flush()
                    stats["ok"] += 1
            if done % 10 == 0 or done == len(todo):
                print(f"进度 {done}/{len(todo)}：成功 {stats['ok']}，失败 {stats['failed']}")
    print(f"完成：成功 {stats['ok']}，失败 {stats['failed']}。失败样本写入 {failed_path}")
    return 0 if stats["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
