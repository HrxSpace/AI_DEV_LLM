#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""端侧 LLM 容量与吞吐估算器（纯标准库，可离线运行）。

用途：
  1. 估算给定模型在指定量化精度、上下文长度、并发数下的权重 / KV Cache / 状态内存；
  2. 用内存带宽估算 decode 理论吞吐上限（只做容量规划，真实性能必须实测）；
  3. 输出 Markdown / CSV 表格，便于写入选型报告。

注意：
  - 参数量来自 Hugging Face safetensors 元数据（2026-12-29 快照，见 README 来源）；
  - Qwen3.5 为混合架构：3/4 层 Gated DeltaNet（固定大小循环状态）+ 1/4 层 Gated Attention（KV 随上下文增长）；
  - Gemma 4 小模型为滑动窗口注意力 + 少量全局注意力；
  - 运行时还会有激活、CUDA 上下文、计算缓冲区、视觉/音频编码器临时内存等，本工具用 overhead 比例近似；
  - 理论吞吐 = 有效带宽 / 每 token 需要读取的字节数，实际受算子效率、batch、KV 读取、框架开销影响，通常明显低于上限。

示例：
  python memory_calc.py --model qwen3.5-4b --ctx 32768 --kv-bits 16
  python memory_calc.py --model qwen3.5-4b --quant Q4_K_M Q8_0 BF16 --ctx 8192 32768 131072
  python memory_calc.py --model gemma-4-e2b --ctx 131072 --quant Q4_K_M --bandwidth 102
  python memory_calc.py --list
"""
from __future__ import annotations

import argparse
import csv
import io
import math
import sys
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional

GIB = 1024 ** 3

# 近似 bits-per-weight（含量化元数据，参考 llama.cpp/GGUF 常见口径；实际随模型/张量类型略变）
QUANT_BITS: Dict[str, float] = {
    "BF16": 16.0,
    "FP16": 16.0,
    "FP8": 8.0,
    "INT8": 8.5,
    "Q8_0": 8.5,
    "Q6_K": 6.56,
    "Q5_K_M": 5.69,
    "Q5_K_S": 5.51,
    "Q4_K_M": 4.85,
    "Q4_K_S": 4.58,
    "Q4_0": 4.5,
    "Q3_K_M": 3.91,
    "Q3_K_S": 3.5,
    "Q2_K": 2.96,
    "IQ2_XXS": 2.06,
    "IQ1_S": 1.56,
}


@dataclass
class ModelPreset:
    key: str
    name: str
    params_b: float                 # 总参数量（十亿），含视觉/音频编码器与嵌入
    active_params_b: float          # 每 token 参与计算的激活参数量（十亿）；dense 与总参数相同
    full_attn_layers: int           # 随上下文增长的全局注意力层数
    kv_heads: int
    head_dim: int
    layers_total: int
    linear_layers: int = 0          # 固定大小循环状态层（Gated DeltaNet/conv）
    linear_state_elems: int = 0     # 每层每序列的循环状态元素数
    sliding_layers: int = 0         # 滑动窗口注意力层
    sliding_window: int = 0
    max_ctx: int = 262144
    default_ctx: int = 8192
    kv_scale_hint: str = ""
    notes: str = ""
    license: str = ""
    release: str = ""


def _qwen35(key: str, name: str, params_b: float, full: int, kv_heads: int,
            layers: int, linear_layers: int, v_heads: int, k_dim: int = 128,
            v_dim: int = 128, max_ctx: int = 262144, release: str = "2026-02") -> ModelPreset:
    # 每层 Gated DeltaNet 状态：value_heads × key_dim × value_dim（保守按 4 字节计）
    return ModelPreset(
        key=key, name=name, params_b=params_b, active_params_b=params_b,
        full_attn_layers=full, kv_heads=kv_heads, head_dim=256, layers_total=layers,
        linear_layers=linear_layers,
        linear_state_elems=v_heads * k_dim * v_dim,
        max_ctx=max_ctx, default_ctx=8192, license="Apache-2.0", release=release,
        kv_scale_hint="仅 1/4 层为全局注意力，KV 增长远小于同规模传统 Transformer",
        notes="Qwen3.5 混合 Gated DeltaNet + Gated Attention，原生多模态（图/视频→文）",
    )


def build_presets() -> Dict[str, ModelPreset]:
    presets = [
        _qwen35("qwen3.5-0.8b", "Qwen3.5-0.8B", 0.8734, 6, 2, 24, 18, 16),
        _qwen35("qwen3.5-2b", "Qwen3.5-2B", 2.2741, 6, 2, 24, 18, 16),
        _qwen35("qwen3.5-4b", "Qwen3.5-4B", 4.6599, 8, 4, 32, 24, 32),
        _qwen35("qwen3.5-9b", "Qwen3.5-9B", 9.6531, 8, 4, 32, 24, 32),
        _qwen35("qwen3.5-27b", "Qwen3.5-27B", 27.7814, 16, 4, 64, 48, 48),
        _qwen35("qwen3.6-27b", "Qwen3.6-27B", 27.7814, 16, 4, 64, 48, 48, release="2026-04"),
        _qwen35("qwen3.8-27b", "Qwen3.8-27B", 27.7814, 16, 4, 64, 48, 48, release="2026-08"),
        ModelPreset(
            key="qwen3.5-35b-a3b", name="Qwen3.5-35B-A3B", params_b=35.9518,
            active_params_b=3.0, full_attn_layers=10, kv_heads=2, head_dim=256,
            layers_total=40, linear_layers=30, linear_state_elems=32 * 128 * 128,
            max_ctx=262144, default_ctx=8192, license="Apache-2.0", release="2026-02",
            kv_scale_hint="MoE 35B 总参数 / 3B 激活；权重需全量驻留，速度接近 3B dense",
            notes="Qwen3.5 MoE，原生多模态；低内存设备不适合（4-bit 仍需 ~20GB 级）",
        ),
        ModelPreset(
            key="qwen4-35b-a3b", name="Qwen4-35B-A3B", params_b=56.8233,
            active_params_b=3.0, full_attn_layers=10, kv_heads=2, head_dim=256,
            layers_total=40, linear_layers=30, linear_state_elems=32 * 128 * 128,
            max_ctx=1048576, default_ctx=8192, license="Apache-2.0", release="2026-12",
            kv_scale_hint="35B 主干 + 20B n-gram embedding + 2B MTP，总权重约 57B",
            notes="Qwen4 首个开源权重；内存门槛高于 Qwen3.5-35B-A3B，适合 32GB+ 设备",
        ),
        ModelPreset(
            key="gemma-4-e2b", name="Gemma 4 E2B", params_b=5.1232,
            active_params_b=2.3, full_attn_layers=6, kv_heads=1, head_dim=256,
            layers_total=35, sliding_layers=29, sliding_window=512,
            max_ctx=131072, default_ctx=8192, license="Apache-2.0", release="2026-03",
            kv_scale_hint="每 6 层 1 层全局注意力 + 512 窗口滑动注意力；含 ~300M 音频编码器",
            notes="总权重 5.1B（含逐层嵌入），有效参数 2.3B；文本+图像+音频输入，端侧友好",
        ),
        ModelPreset(
            key="gemma-4-e4b", name="Gemma 4 E4B", params_b=7.9962,
            active_params_b=4.5, full_attn_layers=7, kv_heads=2, head_dim=256,
            layers_total=42, sliding_layers=35, sliding_window=512,
            max_ctx=131072, default_ctx=8192, license="Apache-2.0", release="2026-03",
            kv_scale_hint="每 6 层 1 层全局注意力 + 512 窗口滑动注意力；含 ~300M 音频编码器",
            notes="总权重 8.0B，有效参数 4.5B；文本+图像+音频输入",
        ),
        ModelPreset(
            key="minicpm5-15b-a2.5b", name="MiniCPM5-15B-A2.5B", params_b=15.0026,
            active_params_b=2.5, full_attn_layers=28, kv_heads=2, head_dim=128,
            layers_total=28, max_ctx=524288, default_ctx=8192, license="Apache-2.0",
            release="2026-11", kv_scale_hint="28 层全部为注意力，KV 随上下文线性增长",
            notes="MoE 15B 总参 / 2.5B 激活；官方称手机端可达 52 tok/s（特定条件）",
        ),
        ModelPreset(
            key="minicpm5-2b", name="MiniCPM5-2B", params_b=2.5168,
            active_params_b=2.5168, full_attn_layers=42, kv_heads=2, head_dim=128,
            layers_total=42, max_ctx=131072, default_ctx=8192, license="Apache-2.0",
            release="2026-09", notes="dense 2B，端侧纯文本",
        ),
        ModelPreset(
            key="minicpm5-1b", name="MiniCPM5-1B", params_b=1.0806,
            active_params_b=1.0806, full_attn_layers=24, kv_heads=2, head_dim=128,
            layers_total=24, max_ctx=131072, default_ctx=8192, license="Apache-2.0",
            release="2026-05", notes="dense 1B，端侧纯文本",
        ),
        ModelPreset(
            key="lfm3-omni-2b", name="LFM3-Omni-2B", params_b=2.1669,
            active_params_b=2.1669, full_attn_layers=6, kv_heads=4, head_dim=128,
            layers_total=24, linear_layers=12, linear_state_elems=4 * 128 * 128,
            sliding_layers=6, sliding_window=256, max_ctx=128000, default_ctx=8192,
            license="LFM Open License v1.0", release="2026-10",
            kv_scale_hint="conv + 滑动窗口 + 6 层全局注意力；另有视觉/音频编码器",
            notes="2.2B 全模态：文本/图/视频/音频输入，文本/语音输出；许可证非 Apache",
        ),
        ModelPreset(
            key="deepseek-r1-distill-qwen-1.5b", name="DeepSeek-R1-Distill-Qwen-1.5B",
            params_b=1.7771, active_params_b=1.7771, full_attn_layers=28, kv_heads=2,
            head_dim=128, layers_total=28, max_ctx=131072, default_ctx=8192,
            license="MIT", release="2025-01",
            notes="R1 推理蒸馏版；长思维链输出会显著增加延迟，端侧建议限制 max_tokens",
        ),
        ModelPreset(
            key="deepseek-r1-distill-qwen-7b", name="DeepSeek-R1-Distill-Qwen-7B",
            params_b=7.6156, active_params_b=7.6156, full_attn_layers=28, kv_heads=4,
            head_dim=128, layers_total=28, max_ctx=131072, default_ctx=8192,
            license="MIT", release="2025-01", notes="R1 推理蒸馏版，传统 Transformer",
        ),
        ModelPreset(
            key="deepseek-r1-0528-qwen3-8b", name="DeepSeek-R1-0528-Qwen3-8B",
            params_b=8.1907, active_params_b=8.1907, full_attn_layers=36, kv_heads=8,
            head_dim=128, layers_total=36, max_ctx=131072, default_ctx=8192,
            license="MIT", release="2025-05", notes="R1-0528 蒸馏到 Qwen3-8B-Base",
        ),
        ModelPreset(
            key="deepseek-r1-distill-qwen-14b", name="DeepSeek-R1-Distill-Qwen-14B",
            params_b=14.7700, active_params_b=14.7700, full_attn_layers=48, kv_heads=8,
            head_dim=128, layers_total=48, max_ctx=131072, default_ctx=8192,
            license="MIT", release="2025-01", notes="R1 推理蒸馏版",
        ),
        ModelPreset(
            key="deepseek-ocr-2", name="DeepSeek-OCR-2", params_b=3.3891,
            active_params_b=3.3891, full_attn_layers=12, kv_heads=10, head_dim=128,
            layers_total=12, max_ctx=8192, default_ctx=4096, license="Apache-2.0",
            release="2026-01", notes="视觉因果流 OCR；视觉 token 数量随图像分辨率变化，需额外预留",
        ),
        ModelPreset(
            key="qwen3-vl-2b", name="Qwen3-VL-2B-Instruct", params_b=2.1275,
            active_params_b=2.1275, full_attn_layers=28, kv_heads=8, head_dim=128,
            layers_total=28, max_ctx=262144, default_ctx=8192, license="Apache-2.0",
            release="2025-10", notes="近似值：图像 token 会额外占用上下文；以官方 config 为准",
        ),
        ModelPreset(
            key="qwen3-vl-4b", name="Qwen3-VL-4B-Instruct", params_b=4.4378,
            active_params_b=4.4378, full_attn_layers=36, kv_heads=8, head_dim=128,
            layers_total=36, max_ctx=262144, default_ctx=8192, license="Apache-2.0",
            release="2025-10", notes="近似值：图像 token 会额外占用上下文；以官方 config 为准",
        ),
        ModelPreset(
            key="qwen3-vl-8b", name="Qwen3-VL-8B-Instruct", params_b=8.7671,
            active_params_b=8.7671, full_attn_layers=36, kv_heads=8, head_dim=128,
            layers_total=36, max_ctx=262144, default_ctx=8192, license="Apache-2.0",
            release="2025-10", notes="近似值：图像 token 会额外占用上下文；以官方 config 为准",
        ),
    ]
    return {p.key: p for p in presets}


PRESETS = build_presets()


def kv_cache_bytes(p: ModelPreset, ctx: int, batch: int, kv_bits: float) -> float:
    """全局注意力 KV + 滑动窗口 KV（字节）。"""
    elem_bytes = kv_bits / 8.0
    full = 2 * p.full_attn_layers * p.kv_heads * p.head_dim * ctx * batch * elem_bytes
    sliding = 0.0
    if p.sliding_layers and p.sliding_window:
        sliding = 2 * p.sliding_layers * p.kv_heads * p.head_dim * min(ctx, p.sliding_window) * batch * elem_bytes
    return full + sliding


def state_bytes(p: ModelPreset, batch: int) -> float:
    """循环状态（Gated DeltaNet 等），保守按 FP32 计，并加 10% 卷积/对齐开销。"""
    if not (p.linear_layers and p.linear_state_elems):
        return 0.0
    return p.linear_layers * p.linear_state_elems * 4.0 * batch * 1.10


def estimate(p: ModelPreset, quant: str, ctx: int, batch: int = 1, kv_bits: float = 16.0,
             overhead_ratio: float = 0.10, overhead_fixed_gb: float = 0.3) -> Dict[str, float]:
    bits = QUANT_BITS.get(quant.upper())
    if bits is None:
        raise ValueError(f"未知量化类型 {quant!r}，可用：{', '.join(QUANT_BITS)}")
    weights = p.params_b * 1e9 * bits / 8.0
    kv = kv_cache_bytes(p, ctx, batch, kv_bits)
    state = state_bytes(p, batch)
    overhead = weights * overhead_ratio + overhead_fixed_gb * GIB
    total = weights + kv + state + overhead
    return {
        "weights_bytes": weights,
        "kv_bytes": kv,
        "state_bytes": state,
        "overhead_bytes": overhead,
        "total_bytes": total,
        "bits_per_weight": bits,
    }


def theoretical_tps(p: ModelPreset, quant: str, ctx: int, batch: int, kv_bits: float,
                    bandwidth_gbs: float, efficiency: float) -> float:
    """理论 decode 吞吐上限（tokens/s，整批合计）。"""
    est = estimate(p, quant, ctx, batch, kv_bits)
    # 每生成 1 个 token，约需读取：权重 + KV（整批共享/逐序列）+ 循环状态；这里按总占用近似
    bytes_per_step = est["weights_bytes"] + est["kv_bytes"] + est["state_bytes"]
    return bandwidth_gbs * 1e9 * efficiency / bytes_per_step * batch


def prefill_seconds(p: ModelPreset, prompt_tokens: int, peak_tflops: float, mfu: float) -> float:
    """粗略 prefill 时间（秒）：2 × 激活参数 × token 数 /（峰值算力 × 利用率）。"""
    flops = 2.0 * p.active_params_b * 1e9 * prompt_tokens
    return flops / (peak_tflops * 1e12 * mfu)


def fmt_gb(b: float) -> str:
    return f"{b / GIB:.2f}"


def print_table(rows: List[Dict[str, object]], headers: List[str], out_format: str = "markdown") -> None:
    if out_format == "csv":
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=headers)
        w.writeheader()
        for r in rows:
            w.writerow({h: r.get(h, "") for h in headers})
        print(buf.getvalue())
        return
    print("| " + " | ".join(headers) + " |")
    print("| " + " | ".join(["---"] * len(headers)) + " |")
    for r in rows:
        print("| " + " | ".join(str(r.get(h, "")) for h in headers) + " |")


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="端侧 LLM 内存/吞吐估算器（纯标准库）")
    ap.add_argument("--model", help="模型 preset key，例如 qwen3.5-4b；用 --list 查看")
    ap.add_argument("--list", action="store_true", help="列出内置模型 preset")
    ap.add_argument("--quant", nargs="+", default=["Q4_K_M"], help="量化类型：Q4_K_M Q8_0 BF16 ...")
    ap.add_argument("--ctx", nargs="+", type=int, default=None, help="上下文长度（可多个）")
    ap.add_argument("--batch", type=int, default=1, help="并发序列数（默认 1）")
    ap.add_argument("--kv-bits", type=float, default=16.0, help="KV cache 精度位数（默认 16；8 表示 Q8 KV）")
    ap.add_argument("--overhead-ratio", type=float, default=0.10, help="运行时开销比例（默认 0.10）")
    ap.add_argument("--overhead-fixed-gb", type=float, default=0.3, help="固定运行时开销 GiB（默认 0.3）")
    ap.add_argument("--bandwidth", type=float, default=0.0, help="内存带宽 GB/s，给出后估算理论 decode tok/s")
    ap.add_argument("--efficiency", type=float, default=0.55, help="带宽有效利用率 0-1（默认 0.55）")
    ap.add_argument("--peak-tflops", type=float, default=0.0, help="峰值算力 TFLOPS，给出后估算 prefill 时间")
    ap.add_argument("--mfu", type=float, default=0.35, help="算力利用率（默认 0.35）")
    ap.add_argument("--prompt-tokens", type=int, default=512, help="prefill 估算的输入 token 数")
    ap.add_argument("--format", choices=["markdown", "csv"], default="markdown")
    args = ap.parse_args(argv)

    if args.list or not args.model:
        rows = []
        for p in PRESETS.values():
            rows.append({
                "key": p.key, "name": p.name, "总参数B": f"{p.params_b:.2f}",
                "激活B": f"{p.active_params_b:.2f}", "层数": p.layers_total,
                "全局注意力层": p.full_attn_layers, "KV头": p.kv_heads, "head_dim": p.head_dim,
                "最大上下文": p.max_ctx, "许可": p.license, "发布": p.release,
            })
        print_table(rows, ["key", "name", "总参数B", "激活B", "层数", "全局注意力层", "KV头", "head_dim", "最大上下文", "许可", "发布"])
        print("\n说明：参数来自 Hugging Face safetensors 元数据；Qwen3.5 的线性注意力层只保留固定状态，因此 KV 增长远小于传统模型。")
        return 0

    if args.model not in PRESETS:
        print(f"错误：未知模型 {args.model!r}。用 --list 查看可用 key。", file=sys.stderr)
        return 2
    p = PRESETS[args.model]
    ctxs = args.ctx or [p.default_ctx]

    rows = []
    for quant in args.quant:
        for ctx in ctxs:
            if ctx > p.max_ctx:
                print(f"警告：ctx={ctx} 超过官方最大上下文 {p.max_ctx}，结果仅供参考。", file=sys.stderr)
            est = estimate(p, quant, ctx, args.batch, args.kv_bits, args.overhead_ratio, args.overhead_fixed_gb)
            row = {
                "模型": p.name, "量化": quant, "上下文": ctx, "batch": args.batch,
                "KV精度": f"Q{int(args.kv_bits)}" if args.kv_bits in (8, 16) else f"{args.kv_bits}bit",
                "权重GiB": fmt_gb(est["weights_bytes"]),
                "KV_GiB": fmt_gb(est["kv_bytes"]),
                "状态MiB": f"{est['state_bytes'] / 1024**2:.1f}",
                "开销GiB": fmt_gb(est["overhead_bytes"]),
                "合计GiB": fmt_gb(est["total_bytes"]),
            }
            if args.bandwidth > 0:
                tps = theoretical_tps(p, quant, ctx, args.batch, args.kv_bits, args.bandwidth, args.efficiency)
                row["理论tok/s"] = f"{tps:.1f}"
            if args.peak_tflops > 0:
                row[f"prefill秒({args.prompt_tokens}tok)"] = f"{prefill_seconds(p, args.prompt_tokens, args.peak_tflops, args.mfu):.2f}"
            rows.append(row)

    headers = list(rows[0].keys())
    print(f"# {p.name} 容量估算（{p.license}，{p.release}）")
    if p.kv_scale_hint:
        print(f"\n> {p.kv_scale_hint}")
    if p.notes:
        print(f"> {p.notes}")
    print()
    print_table(rows, headers, args.format)
    print("\n注：合计 = 权重 + KV + 循环状态 + 运行时开销；估算为规划用，需在目标设备用 llama-bench/实际服务压测验证。")
    if args.bandwidth > 0:
        print(f"理论 tok/s = 带宽 {args.bandwidth} GB/s × 利用率 {args.efficiency} ÷ 每步读取字节；真实值通常更低。")
    if args.peak_tflops > 0:
        print(f"prefill 估算 = 2 × 激活参数 × {args.prompt_tokens} tokens ÷（{args.peak_tflops} TFLOPS × MFU {args.mfu}），未计注意力与视觉编码器开销。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
