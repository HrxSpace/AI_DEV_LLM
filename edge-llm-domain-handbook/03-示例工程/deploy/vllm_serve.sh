#!/usr/bin/env bash
# vLLM 启动示例（Linux + NVIDIA GPU；Qwen3.5-4B 16-bit 或量化权重）
# 说明：
#   - Qwen3.5 需要较新的 vLLM（官方提示旧版本如 0.16.0 不支持）；请先升级并按官方文档确认；
#   - 多模态 Qwen3.5 在 vLLM 中通常可直接加载完整 HF 目录；量化版可用 AWQ/GPTQ/FP8 等；
#   - --tool-call-parser / --reasoning-parser 参数名随 vLLM 版本变化，请用 `vllm serve --help` 核对；
#   - 本脚本仅作起点，生产环境请配置认证、TLS、反向代理、限流与日志。
set -euo pipefail

MODEL_PATH="${MODEL_PATH:-Qwen/Qwen3.5-4B}"
SERVED_NAME="${SERVED_NAME:-qwen3.5-4b}"
PORT="${PORT:-8000}"
MAX_MODEL_LEN="${MAX_MODEL_LEN:-32768}"
GPU_UTIL="${GPU_UTIL:-0.90}"
MAX_NUM_SEQS="${MAX_NUM_SEQS:-8}"

args=(
  "$MODEL_PATH"
  --served-model-name "$SERVED_NAME"
  --host 127.0.0.1
  --port "$PORT"
  --max-model-len "$MAX_MODEL_LEN"
  --gpu-memory-utilization "$GPU_UTIL"
  --max-num-seqs "$MAX_NUM_SEQS"
  --trust-remote-code
)
# 若当前 vLLM 版本支持以下参数，可取消注释（Qwen3.5 工具调用/思考解析）：
# args+=(--tool-call-parser qwen3_coder --reasoning-parser qwen3)
if [[ -n "${EXTRA_ARGS:-}" ]]; then
  # shellcheck disable=SC2206
  extra=( $EXTRA_ARGS ); args+=("${extra[@]}")
fi

echo "启动 vLLM：vllm serve ${args[*]}"
exec vllm serve "${args[@]}"
