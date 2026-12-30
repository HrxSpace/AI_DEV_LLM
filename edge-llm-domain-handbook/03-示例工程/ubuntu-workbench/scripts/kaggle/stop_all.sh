#!/usr/bin/env bash
# 停止由 start_all.sh 启动的 Advisor / TrainBench / cloudflared。
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

PID_DIR="$STATE_DIR/pids"
if [ ! -d "$PID_DIR" ]; then
  info "没有 PID 目录：$PID_DIR"
  exit 0
fi

for name in advisor trainbench cloudflared; do
  f="$PID_DIR/$name.pid"
  if [ ! -f "$f" ]; then
    info "$name：无 PID 文件。"
    continue
  fi
  pid="$(cat "$f" 2>/dev/null || true)"
  if [ -z "$pid" ]; then
    rm -f "$f"
    info "$name：PID 文件为空，已删除。"
    continue
  fi
  if kill -0 "$pid" 2>/dev/null; then
    kill "$pid" 2>/dev/null || true
    sleep 1
    if kill -0 "$pid" 2>/dev/null; then
      kill -9 "$pid" 2>/dev/null || true
    fi
    ok "$name：已停止（PID $pid）。"
  else
    info "$name：进程已不在（PID $pid）。"
  fi
  rm -f "$f"
done
echo "提示：TrainBench/ms-swift 可能还有子进程；如仍占用 GPU，用 nvidia-smi / ps 检查后手工清理。"
