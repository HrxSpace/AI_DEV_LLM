#!/usr/bin/env bash
# 启动 llama.cpp llama-server（Linux / macOS / WSL）
# 用法：
#   MODEL_PATH=/models/Qwen3.5-4B-Q4_K_M.gguf MMPROJ_PATH=/models/mmproj-F16.gguf ./llama_server.sh
# 说明：
#   - Qwen3.5 多模态必须加载 --mmproj；纯文本可留空；
#   - --reasoning off 关闭默认思考以降低延迟；
#   - 参数以 `llama-server --help` 为准；旧版 llama.cpp 请先升级。
set -euo pipefail

EXE="${LLAMA_SERVER:-llama-server}"
MODEL_PATH="${MODEL_PATH:?请设置 MODEL_PATH}"
MMPROJ_PATH="${MMPROJ_PATH:-}"
ALIAS="${ALIAS:-qwen3.5-4b}"
PORT="${PORT:-8080}"
CTX_SIZE="${CTX_SIZE:-32768}"
GPU_LAYERS="${GPU_LAYERS:-99}"
THREADS="${THREADS:-0}"
REASONING="${REASONING:-off}"

args=(
  --model "$MODEL_PATH"
  --alias "$ALIAS"
  --host 127.0.0.1
  --port "$PORT"
  --ctx-size "$CTX_SIZE"
  --n-gpu-layers "$GPU_LAYERS"
  --jinja
  --reasoning "$REASONING"
  --flash-attn auto
)
if [[ -n "$MMPROJ_PATH" ]]; then args+=(--mmproj "$MMPROJ_PATH"); fi
if [[ "$THREADS" -gt 0 ]]; then args+=(--threads "$THREADS"); fi
if [[ -n "${EXTRA_ARGS:-}" ]]; then
  # shellcheck disable=SC2206
  extra=( $EXTRA_ARGS ); args+=("${extra[@]}")
fi

echo "启动：$EXE ${args[*]}"
echo "API: http://127.0.0.1:${PORT}/v1  (Ctrl+C 停止)"
exec "$EXE" "${args[@]}"
