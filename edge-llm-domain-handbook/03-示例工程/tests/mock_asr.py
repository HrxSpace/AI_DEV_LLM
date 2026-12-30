#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试用 Mock ASR：读取音频路径，输出固定转写文本。"""
import os
import sys

if len(sys.argv) < 2 or not os.path.exists(sys.argv[1]):
    print("用法：mock_asr.py <audio.wav>", file=sys.stderr)
    sys.exit(2)
print("空压机排气温度过高应该怎么处理？")
