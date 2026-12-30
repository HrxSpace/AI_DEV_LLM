#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OpenAI 兼容接口的极简命令行客户端（纯标准库）。

支持：
  - 单轮/多轮文本对话（流式）；
  - 图片输入（--image，base64 data URL，需服务端为 VLM，如 llama.cpp + mmproj / vLLM / Ollama）；
  - 查看模型列表；
  - 显示 reasoning_content（思考模式）；
  - 通过 --extra-body 传入服务端特有参数（如关闭 thinking）。

示例：
  python chat_client.py --base-url http://127.0.0.1:8080/v1 --model qwen3.5-4b "你好"
  python chat_client.py --base-url http://127.0.0.1:8080/v1 --model qwen3.5-4b --image photo.jpg "这张图里有什么？"
  python chat_client.py --base-url http://127.0.0.1:8080/v1 --models
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import sys
import urllib.request
from typing import Any, Dict, List, Optional


def http_json(url: str, api_key: str, payload: Optional[Dict[str, Any]] = None, timeout: int = 300) -> Any:
    headers = {"Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


def image_data_url(path: str) -> str:
    mime = mimetypes.guess_type(path)[0] or "image/jpeg"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def stream_chat(base_url: str, api_key: str, model: str, messages: List[Dict[str, Any]],
                temperature: float, max_tokens: int, extra: Optional[Dict[str, Any]], show_reasoning: bool) -> str:
    payload: Dict[str, Any] = {"model": model, "messages": messages, "temperature": temperature,
                               "max_tokens": max_tokens, "stream": True}
    if extra:
        payload.update(extra)
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "text/event-stream",
                 **({"Authorization": f"Bearer {api_key}"} if api_key else {})}, method="POST")
    out: List[str] = []
    with urllib.request.urlopen(req, timeout=600) as r:
        for raw in r:
            line = raw.decode("utf-8", errors="replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                obj = json.loads(data)
            except json.JSONDecodeError:
                continue
            for ch in obj.get("choices") or []:
                delta = ch.get("delta") or {}
                rc = delta.get("reasoning_content")
                if rc and show_reasoning:
                    print(rc, end="", flush=True)
                piece = delta.get("content")
                if piece:
                    out.append(str(piece))
                    print(piece, end="", flush=True)
    print()
    return "".join(out)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="OpenAI 兼容接口极简客户端")
    ap.add_argument("prompt", nargs="?", default="", help="用户输入")
    ap.add_argument("--base-url", default="http://127.0.0.1:8080/v1")
    ap.add_argument("--model", default="")
    ap.add_argument("--api-key-env", default="OPENAI_API_KEY")
    ap.add_argument("--system", default="")
    ap.add_argument("--image", action="append", default=[], help="图片路径，可多次指定")
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--extra-body", default="", help='附加 JSON，如 \'{"chat_template_kwargs":{"enable_thinking":false}}\'')
    ap.add_argument("--show-reasoning", action="store_true")
    ap.add_argument("--models", action="store_true", help="列出服务端模型")
    ap.add_argument("--no-stream", action="store_true")
    args = ap.parse_args(argv)
    api_key = os.environ.get(args.api_key_env, "")

    if args.models:
        data = http_json(args.base_url.rstrip("/") + "/models", api_key)
        for m in data.get("data") or []:
            print(m.get("id"))
        return 0
    if not args.prompt:
        ap.error("需要 prompt，或使用 --models")
    model = args.model
    if not model:
        data = http_json(args.base_url.rstrip("/") + "/models", api_key)
        models = data.get("data") or []
        if not models:
            print("错误：服务端未返回模型，请用 --model 指定", file=sys.stderr)
            return 2
        model = models[0]["id"]
    messages: List[Dict[str, Any]] = []
    if args.system:
        messages.append({"role": "system", "content": args.system})
    if args.image:
        content: List[Dict[str, Any]] = [{"type": "text", "text": args.prompt}]
        for p in args.image:
            content.append({"type": "image_url", "image_url": {"url": image_data_url(p)}})
        messages.append({"role": "user", "content": content})
    else:
        messages.append({"role": "user", "content": args.prompt})
    extra = json.loads(args.extra_body) if args.extra_body else None
    if args.no_stream:
        payload: Dict[str, Any] = {"model": model, "messages": messages, "temperature": args.temperature,
                                   "max_tokens": args.max_tokens, "stream": False}
        if extra:
            payload.update(extra)
        resp = http_json(args.base_url.rstrip("/") + "/chat/completions", api_key, payload)
        msg = (resp.get("choices") or [{}])[0].get("message") or {}
        if args.show_reasoning and msg.get("reasoning_content"):
            print(msg["reasoning_content"])
        print(msg.get("content") or "")
    else:
        stream_chat(args.base_url, api_key, model, messages, args.temperature, args.max_tokens, extra, args.show_reasoning)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
