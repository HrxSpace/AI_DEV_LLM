#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试用 Mock TTS：从 stdin 读文本，生成 0.5 秒 440Hz 正弦波 WAV 到指定路径。"""
import math
import struct
import sys
import wave

if len(sys.argv) < 2:
    print("用法：mock_tts.py <out.wav>", file=sys.stderr)
    sys.exit(2)
text = sys.stdin.read()
out = sys.argv[1]
sr = 16000
with wave.open(out, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    frames = []
    for i in range(int(sr * 0.5)):
        v = 0.2 * math.sin(2 * math.pi * 440 * i / sr)
        frames.append(struct.pack("<h", int(v * 32767)))
    w.writeframes(b"".join(frames))
print(f"mock_tts wrote {out} ({len(text)} chars)", file=sys.stderr)
