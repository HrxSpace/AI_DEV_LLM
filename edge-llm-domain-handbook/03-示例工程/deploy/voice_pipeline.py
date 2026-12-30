#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""端侧语音对话最小流水线：WAV/麦克风 → VAD(可选) → ASR → 本地 LLM → TTS。

设计原则：
  - 核心依赖只用标准库；ASR/TTS 后端按需懒加载，便于在 PC / ARM 开发板上替换；
  - 支持文件模式（--wav）用于回归测试，也支持麦克风模式（--mic，需 sounddevice）；
  - 支持 command 后端：把任意 CLI（whisper.cpp、sherpa-onnx、piper 等）接进来；
  - 不实现复杂全双工/打断；生产级打断与流式 TTS 见手册第 08 章。

ASR 后端：
  faster-whisper : --asr-backend faster-whisper --asr-model small --asr-device cpu --asr-compute-type int8
  qwen3-asr      : --asr-backend qwen3-asr --asr-model Qwen/Qwen3-ASR-1.7B --asr-device-map cuda:0
  command        : --asr-backend command --asr-command "python tests/mock_asr.py {audio}"（stdout 为转写文本）

TTS 后端：
  none           : 只输出文本
  piper          : --tts-backend piper --piper-model zh_CN-huayan-medium.onnx
  command        : --tts-backend command --tts-command "python tests/mock_tts.py {out}"（文本从 stdin 传入；也支持 {text} 占位）

示例：
  python voice_pipeline.py --wav samples/demo.wav --llm-base-url http://127.0.0.1:8080/v1 --llm-model qwen3.5-4b ^
      --asr-backend command --asr-command "python tests/mock_asr.py {audio}" ^
      --tts-backend command --tts-command "python tests/mock_tts.py {out}" --output-wav samples/reply.wav
  python voice_pipeline.py --mic --llm-base-url http://127.0.0.1:8080/v1 --llm-model qwen3.5-4b ^
      --asr-backend faster-whisper --asr-model small --tts-backend piper --piper-model zh_CN-huayan-medium.onnx
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import wave
from typing import Any, Dict, List, Optional


def wav_duration(path: str) -> Optional[float]:
    try:
        with wave.open(path, "rb") as w:
            return w.getnframes() / float(w.getframerate())
    except Exception:
        return None


def quote_for_shell(s: str) -> str:
    if os.name == "nt":
        # 简单 Windows 引号转义；路径/文本含双引号时转义
        return '"' + s.replace('"', '\\"') + '"'
    return shlex.quote(s)


def transcribe(args: argparse.Namespace, audio_path: str) -> str:
    backend = args.asr_backend
    if backend == "command":
        if not args.asr_command:
            raise SystemExit("--asr-backend command 需要 --asr-command")
        cmd = args.asr_command.replace("{audio}", quote_for_shell(audio_path))
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=args.asr_timeout)
        if p.returncode != 0:
            raise SystemExit(f"ASR 命令失败（{p.returncode}）：{p.stderr[:500]}")
        return p.stdout.strip()
    if backend == "faster-whisper":
        try:
            from faster_whisper import WhisperModel  # type: ignore
        except Exception as e:
            raise SystemExit("未安装 faster-whisper：pip install faster-whisper") from e
        model = WhisperModel(args.asr_model or "small", device=args.asr_device or "auto",
                             compute_type=args.asr_compute_type or "int8")
        segments, info = model.transcribe(audio_path, language=(args.language or None), vad_filter=True)
        return "".join(s.text for s in segments).strip()
    if backend == "qwen3-asr":
        try:
            import torch  # type: ignore
            from qwen_asr import Qwen3ASRModel  # type: ignore
        except Exception as e:
            raise SystemExit("未安装 qwen-asr/torch：pip install -U qwen-asr（按官方文档配置 CUDA）") from e
        model = Qwen3ASRModel.from_pretrained(args.asr_model or "Qwen/Qwen3-ASR-1.7B",
                                              dtype=torch.bfloat16, device_map=args.asr_device_map or "cuda:0")
        results = model.transcribe(audio=audio_path, language=(args.language or None))
        return (results[0].text or "").strip()
    raise SystemExit(f"未知 ASR 后端：{backend}")


def chat(base_url: str, api_key: str, model: str, messages: List[Dict[str, Any]],
         temperature: float, max_tokens: int, timeout: int, extra: Optional[Dict[str, Any]]) -> str:
    payload: Dict[str, Any] = {"model": model, "messages": messages, "temperature": temperature,
                               "max_tokens": max_tokens, "stream": False}
    if extra:
        payload.update(extra)
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json",
                 **({"Authorization": f"Bearer {api_key}"} if api_key else {})}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        resp = json.loads(r.read().decode("utf-8", errors="replace"))
    choices = resp.get("choices") or []
    if not choices:
        raise RuntimeError(f"LLM 响应缺少 choices：{str(resp)[:300]}")
    msg = choices[0].get("message") or {}
    content = msg.get("content")
    if isinstance(content, list):
        content = "\n".join(str(p.get("text", "")) for p in content if isinstance(p, dict))
    return str(content or "").strip()


def synthesize(args: argparse.Namespace, text: str, out_path: str) -> None:
    backend = args.tts_backend
    if backend == "none":
        return
    if backend == "piper":
        exe = shutil.which("piper") or shutil.which("piper.exe")
        if not exe:
            raise SystemExit("未找到 piper 可执行文件，请安装 piper-tts 或使用 --tts-backend command")
        if not args.piper_model:
            raise SystemExit("--tts-backend piper 需要 --piper-model")
        cmd = [exe, "--model", args.piper_model, "--output_file", out_path]
        p = subprocess.run(cmd, input=text, text=True, capture_output=True, timeout=args.tts_timeout)
        if p.returncode != 0:
            raise SystemExit(f"piper 合成失败（{p.returncode}）：{p.stderr[:500]}")
        return
    if backend == "command":
        if not args.tts_command:
            raise SystemExit("--tts-backend command 需要 --tts-command")
        cmd = args.tts_command.replace("{out}", quote_for_shell(out_path)).replace("{text}", quote_for_shell(text))
        p = subprocess.run(cmd, shell=True, input=text, text=True, capture_output=True, timeout=args.tts_timeout)
        if p.returncode != 0:
            raise SystemExit(f"TTS 命令失败（{p.returncode}）：{p.stderr[:500]}")
        return
    raise SystemExit(f"未知 TTS 后端：{backend}")


def record_until_silence(sample_rate: int = 16000, frame_ms: int = 30, threshold: float = 0.02,
                         silence_ms: int = 800, max_s: float = 15.0) -> bytes:
    """简单能量 VAD 录音（麦克风模式）。依赖 sounddevice + numpy。"""
    try:
        import numpy as np  # type: ignore
        import sounddevice as sd  # type: ignore
    except Exception as e:
        raise SystemExit("麦克风模式需要 sounddevice 和 numpy：pip install sounddevice numpy") from e
    frame_len = int(sample_rate * frame_ms / 1000)
    frames: List[bytes] = []
    silent = 0
    speech_started = False
    print("请开始说话（检测到静音后自动结束）...", flush=True)
    with sd.InputStream(samplerate=sample_rate, channels=1, dtype="int16") as stream:
        t0 = time.time()
        while time.time() - t0 < max_s:
            data, _ = stream.read(frame_len)
            frames.append(data.tobytes())
            rms = float(np.sqrt(np.mean((data.astype("float32") / 32768.0) ** 2)))
            if rms >= threshold:
                speech_started = True
                silent = 0
            elif speech_started:
                silent += frame_ms
                if silent >= silence_ms:
                    break
    if not speech_started:
        return b""
    pcm = b"".join(frames)
    fd, path = tempfile.mkstemp(suffix=".wav", prefix="voice_in_")
    os.close(fd)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sample_rate); w.writeframes(pcm)
    return path.encode("utf-8")  # 返回路径（bytes 仅用于统一返回类型）


def play_wav(path: str) -> None:
    try:
        import sounddevice as sd  # type: ignore
        import soundfile as sf  # type: ignore
        data, sr = sf.read(path)
        sd.play(data, sr)
        sd.wait()
    except Exception as e:
        print(f"[提示] 未播放音频（缺少 sounddevice/soundfile 或设备）：{e}", file=sys.stderr)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="端侧语音对话最小流水线（ASR → LLM → TTS）")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--wav", help="输入 WAV 文件（16k 单声道最佳）")
    src.add_argument("--mic", action="store_true", help="从麦克风录音（能量 VAD）")
    ap.add_argument("--language", default="", help="ASR 语言，如 zh/en；空为自动")
    ap.add_argument("--asr-backend", choices=["faster-whisper", "qwen3-asr", "command"], default="faster-whisper")
    ap.add_argument("--asr-model", default="small")
    ap.add_argument("--asr-device", default="auto")
    ap.add_argument("--asr-compute-type", default="int8")
    ap.add_argument("--asr-device-map", default="cuda:0")
    ap.add_argument("--asr-command", default="")
    ap.add_argument("--asr-timeout", type=int, default=300)
    ap.add_argument("--llm-base-url", default="http://127.0.0.1:8080/v1")
    ap.add_argument("--llm-model", required=True)
    ap.add_argument("--api-key-env", default="OPENAI_API_KEY")
    ap.add_argument("--system", default="你是一个简洁、可靠的中文语音助手。回答适合口语播报，先给结论再给必要步骤。")
    ap.add_argument("--temperature", type=float, default=0.3)
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--llm-timeout", type=int, default=300)
    ap.add_argument("--extra-body", default="", help='如 \'{"chat_template_kwargs":{"enable_thinking":false}}\' 以降低延迟')
    ap.add_argument("--no-llm", action="store_true", help="只做 ASR，不调用 LLM/TTS")
    ap.add_argument("--tts-backend", choices=["none", "piper", "command"], default="none")
    ap.add_argument("--piper-model", default="")
    ap.add_argument("--tts-command", default="")
    ap.add_argument("--tts-timeout", type=int, default=300)
    ap.add_argument("--output-wav", default="reply.wav")
    ap.add_argument("--play", action="store_true", help="播放合成音频（需 sounddevice/soundfile）")
    ap.add_argument("--log", default="", help="可选：保存运行记录 JSON")
    args = ap.parse_args(argv)

    wav_path = args.wav
    timings: Dict[str, Any] = {}
    t_all = time.perf_counter()
    if args.mic:
        rec = record_until_silence()
        if not rec:
            print("未检测到语音。", file=sys.stderr)
            return 1
        wav_path = rec.decode("utf-8")
    if not os.path.exists(wav_path):
        print(f"错误：音频不存在：{wav_path}", file=sys.stderr)
        return 2
    print(f"[输入] {wav_path}（{wav_duration(wav_path)} 秒）")
    t0 = time.perf_counter()
    transcript = transcribe(args, wav_path)
    timings["asr_s"] = round(time.perf_counter() - t0, 3)
    print(f"[ASR {timings['asr_s']}s] {transcript}")
    if not transcript:
        print("转写为空，结束。", file=sys.stderr)
        return 1
    answer = ""
    if not args.no_llm:
        extra = json.loads(args.extra_body) if args.extra_body else None
        messages = []
        if args.system:
            messages.append({"role": "system", "content": args.system})
        messages.append({"role": "user", "content": transcript})
        t0 = time.perf_counter()
        answer = chat(args.llm_base_url, os.environ.get(args.api_key_env, ""), args.llm_model,
                      messages, args.temperature, args.max_tokens, args.llm_timeout, extra)
        timings["llm_s"] = round(time.perf_counter() - t0, 3)
        print(f"[LLM {timings['llm_s']}s] {answer}")
        if args.tts_backend != "none":
            t0 = time.perf_counter()
            synthesize(args, answer, args.output_wav)
            timings["tts_s"] = round(time.perf_counter() - t0, 3)
            timings["tts_out"] = os.path.abspath(args.output_wav)
            print(f"[TTS {timings['tts_s']}s] -> {os.path.abspath(args.output_wav)}")
            if args.play:
                play_wav(args.output_wav)
    timings["total_s"] = round(time.perf_counter() - t_all, 3)
    if args.log:
        with open(args.log, "w", encoding="utf-8") as f:
            json.dump({"input": wav_path, "transcript": transcript, "answer": answer,
                       "model": args.llm_model, "timings": timings}, f, ensure_ascii=False, indent=2)
    if args.mic and wav_path.startswith(tempfile.gettempdir()):
        try:
            os.remove(wav_path)
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
