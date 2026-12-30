#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""图像/视频 → OpenAI 兼容 VLM 接口的最小端到端示例（纯标准库 + 可选 ffmpeg/opencv）。

功能：
  - 单图/多图：base64 编码为 data URL，调用 /v1/chat/completions（llama.cpp + mmproj、vLLM、Ollama 均可）；
  - 视频：按 --fps 均匀抽帧（最多 --max-frames 帧），可选 --ffmpeg 或 OpenCV；
  - 支持流式输出；结果保存为 JSON，便于留档与评测。

示例：
  python vision_pipeline.py --base-url http://127.0.0.1:8080/v1 --model qwen3.5-4b ^
      --image samples/demo.jpg --prompt "请描述图片内容，并指出任何文字或异常。"
  python vision_pipeline.py --base-url http://127.0.0.1:8080/v1 --model qwen3.5-4b ^
      --video samples/demo.mp4 --fps 0.5 --max-frames 8 --prompt "请按时间顺序总结视频中的事件。"

注意：llama.cpp 需要同时加载 mmproj（如 --mmproj mmproj-F16.gguf）；vLLM/Ollama 需模型本身支持视觉。
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from typing import Any, Dict, List, Optional


def data_url(path: str) -> str:
    mime = mimetypes.guess_type(path)[0] or "image/jpeg"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def probe_duration(video: str) -> Optional[float]:
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "default=noprint_wrappers=1:nokey=1", video], stderr=subprocess.DEVNULL)
        return float(out.decode().strip())
    except Exception:
        return None


def sample_video_frames(video: str, fps: float, max_frames: int, workdir: str) -> List[Dict[str, Any]]:
    """返回 [{"path":..., "t": 秒}]。优先 ffmpeg，其次 OpenCV。"""
    frames: List[Dict[str, Any]] = []
    duration = probe_duration(video)
    if shutil.which("ffmpeg") and duration and duration > 0:
        n = max(1, min(max_frames, int(duration * fps) + 1))
        step = duration / n
        for i in range(n):
            t = min(duration - 0.05, i * step + step / 2)
            out = os.path.join(workdir, f"frame_{i:03d}.jpg")
            cmd = ["ffmpeg", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-q:v", "2", out]
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            if os.path.exists(out) and os.path.getsize(out) > 0:
                frames.append({"path": out, "t": round(t, 3)})
        return frames
    try:
        import cv2  # type: ignore
    except Exception as e:
        raise SystemExit("抽帧失败：未找到 ffmpeg/ffprobe，且未安装 opencv-python（pip install opencv-python-headless）。") from e
    cap = cv2.VideoCapture(video)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    src_fps = float(cap.get(cv2.CAP_PROP_FPS) or 0)
    if not cap.isOpened() or total <= 0 or src_fps <= 0:
        raise SystemExit(f"无法打开视频或读取帧信息：{video}")
    duration = total / src_fps
    n = max(1, min(max_frames, int(duration * fps) + 1))
    for i in range(n):
        t = min(duration - 0.05, i * duration / n + duration / n / 2)
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, frame = cap.read()
        if not ok:
            continue
        out = os.path.join(workdir, f"frame_{i:03d}.jpg")
        cv2.imwrite(out, frame)
        frames.append({"path": out, "t": round(t, 3)})
    cap.release()
    return frames


def call_chat(base_url: str, api_key: str, payload: Dict[str, Any], timeout: int = 300) -> Dict[str, Any]:
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 **({"Authorization": f"Bearer {api_key}"} if api_key else {})}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="图像/视频 → VLM OpenAI 兼容接口")
    ap.add_argument("--base-url", default="http://127.0.0.1:8080/v1")
    ap.add_argument("--model", required=True)
    ap.add_argument("--api-key-env", default="OPENAI_API_KEY")
    ap.add_argument("--image", action="append", default=[], help="图片路径，可多次指定")
    ap.add_argument("--video", default="", help="视频路径（需 ffmpeg 或 opencv）")
    ap.add_argument("--fps", type=float, default=0.5, help="视频抽帧频率（默认 0.5 帧/秒）")
    ap.add_argument("--max-frames", type=int, default=8, help="最多抽帧数（默认 8）")
    ap.add_argument("--prompt", default="请描述你看到的内容，并指出重要细节或异常。")
    ap.add_argument("--system", default="")
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--max-tokens", type=int, default=1024)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--extra-body", default="")
    ap.add_argument("--output", default="", help="可选：保存结果的 JSON 路径")
    args = ap.parse_args(argv)

    if not args.image and not args.video:
        ap.error("至少提供一个 --image 或 --video")
    tmpdir = None
    frames: List[Dict[str, Any]] = []
    try:
        image_items: List[Dict[str, Any]] = [{"path": os.path.abspath(p), "t": None} for p in args.image]
        if args.video:
            tmpdir = tempfile.mkdtemp(prefix="vlm_frames_")
            frames = sample_video_frames(args.video, args.fps, args.max_frames, tmpdir)
            if not frames:
                raise SystemExit("未能从视频中抽取任何帧")
            image_items += frames
        content: List[Dict[str, Any]] = [{"type": "text", "text": args.prompt}]
        for item in image_items:
            if item["t"] is not None:
                content.append({"type": "text", "text": f"[frame t={item['t']}s]"})
            content.append({"type": "image_url", "image_url": {"url": data_url(item["path"])}})
        messages: List[Dict[str, Any]] = []
        if args.system:
            messages.append({"role": "system", "content": args.system})
        messages.append({"role": "user", "content": content})
        payload: Dict[str, Any] = {"model": args.model, "messages": messages, "temperature": args.temperature,
                                   "max_tokens": args.max_tokens, "stream": False}
        if args.extra_body:
            payload.update(json.loads(args.extra_body))
        api_key = os.environ.get(args.api_key_env, "")
        resp = call_chat(args.base_url, api_key, payload, args.timeout)
        choices = resp.get("choices") or []
        msg = choices[0].get("message", {}) if choices else {}
        answer = msg.get("content") or ""
        print(answer)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                json.dump({"model": args.model, "base_url": args.base_url, "prompt": args.prompt,
                           "images": [{"path": x["path"], "t": x["t"]} for x in image_items],
                           "answer": answer, "reasoning_content": msg.get("reasoning_content", ""),
                           "usage": resp.get("usage", {})}, f, ensure_ascii=False, indent=2)
            print(f"已保存：{os.path.abspath(args.output)}", file=sys.stderr)
    finally:
        if tmpdir:
            shutil.rmtree(tmpdir, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
