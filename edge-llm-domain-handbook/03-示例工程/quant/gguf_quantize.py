#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 Hugging Face 模型转成 GGUF 并按指定量化级别量化（封装 llama.cpp 官方脚本）。

前置：
  - 已克隆并编译 llama.cpp（需要 llama-quantize；convert_hf_to_gguf.py 需要 Python 依赖：pip install -r requirements/requirements-convert_hf_to_gguf.txt）
  - 已安装 huggingface_hub 并下载模型（推荐 hf download <repo> --local-dir <dir>）
  - 对 Qwen3.5 等多模态模型：llama.cpp 通常提供 mmproj 文件；转换时请按官方文档使用 --mmproj / 或使用官方 GGUF 仓库的 mmproj。
    本脚本只负责文本主干转换与量化；多模态投影文件请从官方/可信 GGUF 仓库获取并核对版本。

示例：
  python quant/gguf_quantize.py --src models/Qwen3.5-4B --llama-cpp C:\\tools\\llama.cpp --out-dir models/gguf --quant Q4_K_M Q5_K_M
  python quant/gguf_quantize.py --src models/Qwen3.5-4B --llama-cpp ./llama.cpp --out-dir models/gguf --quant Q4_K_M --imatrix calib.txt
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys


def find_exe(base: str, name: str) -> str:
    for sub in ("", "build/bin", "build/bin/Release", "build/bin/Debug"):
        p = os.path.join(base, sub, name + (".exe" if os.name == "nt" else ""))
        if os.path.isfile(p):
            return p
    found = shutil.which(name)
    if found:
        return found
    raise SystemExit(f"找不到 {name}。请先编译 llama.cpp，或用 --llama-cpp 指向正确目录。")


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def main() -> int:
    ap = argparse.ArgumentParser(description="HF → GGUF → 量化（llama.cpp 封装）")
    ap.add_argument("--src", required=True, help="HF 模型目录（含 config.json / safetensors）")
    ap.add_argument("--llama-cpp", default="llama.cpp", help="llama.cpp 仓库目录")
    ap.add_argument("--out-dir", default="models/gguf")
    ap.add_argument("--quant", nargs="+", default=["Q4_K_M"], help="一个或多个量化类型，如 Q4_K_M Q5_K_M Q8_0")
    ap.add_argument("--imatrix", default="", help="可选 importance matrix 文件（用校准文本生成）")
    ap.add_argument("--convert-script", default="", help="convert_hf_to_gguf.py 路径（默认从 llama-cpp 推断）")
    ap.add_argument("--outtype", default="bf16", choices=["bf16", "f16"], help="中间 GGUF 精度（默认 bf16）")
    ap.add_argument("--f16-name", default="", help="中间 GGUF 文件名（默认 <模型目录名>-<OUTTYPE>.gguf）")
    ap.add_argument("--with-mmproj", action="store_true", help="同时导出多模态投影文件（--mmproj，部分模型支持）")
    ap.add_argument("--keep-f16", action="store_true")
    ap.add_argument("--allow-requantize", action="store_true")
    args = ap.parse_args()

    src = os.path.abspath(args.src)
    if not os.path.isfile(os.path.join(src, "config.json")):
        print(f"错误：{src} 下没有 config.json", file=sys.stderr)
        return 2
    os.makedirs(args.out_dir, exist_ok=True)
    base = os.path.basename(os.path.normpath(src))
    convert = args.convert_script or os.path.join(args.llama_cpp, "convert_hf_to_gguf.py")
    if not os.path.isfile(convert):
        raise SystemExit(f"找不到转换脚本：{convert}；请用 --convert-script 指定")
    quantize = find_exe(args.llama_cpp, "llama-quantize")
    tag = args.outtype.upper()
    f16 = os.path.join(args.out_dir, args.f16_name or f"{base}-{tag}.gguf")
    if not os.path.exists(f16):
        run([sys.executable, convert, src, "--outfile", f16, "--outtype", args.outtype])
    else:
        print(f"复用已有中间权重：{f16}")
    if args.with_mmproj:
        mm_out = os.path.join(args.out_dir, f"mmproj-{base}-{tag}.gguf")
        if not os.path.exists(mm_out):
            run([sys.executable, convert, src, "--outfile", mm_out, "--outtype", args.outtype, "--mmproj"])
        if os.path.exists(mm_out):
            print(f"已生成多模态投影：{mm_out}（{os.path.getsize(mm_out) / 1024**2:.0f} MiB）")
        else:
            print("警告：未找到生成的 mmproj 文件（该模型可能不支持 --mmproj 或文件名不同），请检查输出目录。", file=sys.stderr)
    for q in args.quant:
        out = os.path.join(args.out_dir, f"{base}-{q}.gguf")
        cmd = [quantize, f16, out, q]
        if args.imatrix:
            cmd += ["--imatrix", args.imatrix]
        if args.allow_requantize:
            cmd += ["--allow-requantize"]
        run(cmd)
        print(f"生成：{out}（{os.path.getsize(out) / 1024**3:.2f} GiB）")
    if not args.keep_f16:
        try:
            os.remove(f16)
            print(f"已删除中间 F16：{f16}")
        except OSError:
            pass
    print("完成。请用 llama-bench / 实际服务测试困惑度与领域评测，勿只看文件大小。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
