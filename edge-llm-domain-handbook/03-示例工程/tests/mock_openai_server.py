#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""最小 OpenAI 兼容 Mock 服务，用于离线验证评测/基准/客户端脚本（不用于生产）。

启动：
  python tests/mock_openai_server.py --port 18080
端点：
  POST /v1/chat/completions  （支持 stream=false/true）
  GET  /v1/models
"""
from __future__ import annotations

import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List


def answer_for(messages: List[Dict[str, Any]]) -> str:
    last_user = ""
    all_text = ""
    for m in messages:
        c = m.get("content")
        if isinstance(c, list):
            c = " ".join(str(p.get("text", "")) for p in c if isinstance(p, dict))
        c = str(c or "")
        all_text += "\n" + c
        if m.get("role") == "user":
            last_user = c
    if "候选回答" in all_text and "评分" in all_text:
        return json.dumps({"score": 4, "reason": "mock 裁判：回答覆盖主要要点"}, ensure_ascii=False)
    if "排气温度" in last_user:
        return "常见原因包括冷却水或冷却风不足、散热器堵塞、润滑油不足或油品劣化、温度传感器误报、长时间高负载。"
    if "压差" in last_user:
        return "先确认压差表读数与负载，检查油分芯是否堵塞、油品是否劣化和回油管，必要时停机更换油分芯。"
    if "跳闸" in last_user or "过流" in last_user:
        return "应先断电挂牌，手动盘车确认是否卡滞，再检查电机、接触器、热继电器和变频器报警。"
    if "风扇" in last_user:
        return "不建议继续运行，应停机检查风扇电机、供电和扇叶，排除故障后再启动。"
    if "JSON" in last_user or "device_id" in last_user:
        return '```json\n{"device_id":"A-100","status":"warning","alarm_code":"E05"}\n```'
    return "这是 mock 回复：" + last_user[:60]


def usage_for(messages: List[Dict[str, Any]], content: str) -> Dict[str, int]:
    p = sum(len(str(m.get("content", ""))) for m in messages) // 2 + 8
    c = max(1, len(content) // 2)
    return {"prompt_tokens": p, "completion_tokens": c, "total_tokens": p + c}


class Handler(BaseHTTPRequestHandler):
    server_version = "MockOpenAI/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:  # 静默
        return

    def _json(self, code: int, obj: Dict[str, Any]) -> None:
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path.rstrip("/").endswith("/v1/models"):
            self._json(200, {"object": "list", "data": [{"id": "mock-model", "object": "model"}]})
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if not self.path.rstrip("/").endswith("/chat/completions"):
            self._json(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length", "0") or 0)
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception as e:
            self._json(400, {"error": f"bad json: {e}"})
            return
        messages = body.get("messages") or []
        content = answer_for(messages)
        usage = usage_for(messages, content)
        model = body.get("model", "mock-model")
        if body.get("stream"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            # 把回答拆成若干块，模拟首 token 延迟和流式输出
            time.sleep(0.02)
            chunks = [content[i:i + max(1, len(content) // 4)] for i in range(0, len(content), max(1, len(content) // 4))] or [""]
            for i, ch in enumerate(chunks):
                delta: Dict[str, Any] = {"role": "assistant", "content": ch} if i == 0 else {"content": ch}
                obj = {"id": "chatcmpl-mock", "object": "chat.completion.chunk", "created": int(time.time()),
                       "model": model, "choices": [{"index": 0, "delta": delta, "finish_reason": None}]}
                self.wfile.write(f"data: {json.dumps(obj, ensure_ascii=False)}\n\n".encode("utf-8"))
                self.wfile.flush()
                time.sleep(0.01)
            final = {"id": "chatcmpl-mock", "object": "chat.completion.chunk", "created": int(time.time()),
                     "model": model, "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
                     "usage": usage}
            self.wfile.write(f"data: {json.dumps(final, ensure_ascii=False)}\n\n".encode("utf-8"))
            self.wfile.write(b"data: [DONE]\n\n")
            self.wfile.flush()
            return
        resp = {
            "id": "chatcmpl-mock", "object": "chat.completion", "created": int(time.time()), "model": model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}],
            "usage": usage,
        }
        self._json(200, resp)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=18080)
    args = ap.parse_args()
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Mock OpenAI server on http://{args.host}:{args.port}/v1", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
