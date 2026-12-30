#!/usr/bin/env bash
# 启动 TrainBench（前台；systemd 使用同一脚本）。
# 用法：bash scripts/start_trainbench.sh [--mode npm|source]
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=common.sh
. "$SCRIPT_DIR/common.sh"

MODE="npm"
while [ $# -gt 0 ]; do
  case "$1" in
    --mode) MODE="${2:-}"; shift 2 ;;
    -h|--help) echo "用法：bash scripts/start_trainbench.sh [--mode npm|source]"; exit 0 ;;
    *) echo "未知参数：$1" >&2; exit 2 ;;
  esac
done
case "$MODE" in npm|source) ;; *) err "mode 只能是 npm 或 source"; exit 2 ;; esac

# 优先 Kaggle 复用环境；其次 train-cuda；只有 train-client 时也允许（remote 模式）
PY_ENV=""
for cand in "$TRAIN_KAGGLE_VENV" "$TRAIN_VENV" "$TRAIN_CLIENT_VENV"; do
  if [ -x "$cand/bin/python" ]; then PY_ENV="$cand"; break; fi
done
if [ -z "$PY_ENV" ]; then
  err "未找到训练 Python 环境（train-kaggle / train-cuda / train-client）。"
  echo "Kaggle（2×T4）：python3 packs/packctl.py install --packs core,advisor,train-kaggle --execute --yes --skip-apt"
  echo "请先安装：python3 packs/packctl.py install --packs core,train-cuda --execute --yes"
  echo "或远程：python3 packs/packctl.py install --packs core,train-client --execute --yes"
  exit 1
fi
if ! "$PY_ENV/bin/python" -c "import swift" >/dev/null 2>&1; then
  warn "当前 Python 环境（$PY_ENV）未检测到 ms-swift；TrainBench 启动前检查可能失败。"
  echo "请确认能力包安装成功，或按 ms-swift 5 官方文档安装。"
fi

export TRAINBENCH_HOME
export SWIFT_PYTHON="$PY_ENV/bin/python"
export USE_SWIFT_V5=1
export HOST="${HOST:-127.0.0.1}"
export PORT="${PORT:-3000}"
export TRAINBENCH_ALLOWED_HOSTS="${TRAINBENCH_ALLOWED_HOSTS:-localhost,127.0.0.1}"
# 激活训练 venv：TrainBench 的启动检查会使用 PATH 中的 python/swift
# shellcheck disable=SC1091
. "$PY_ENV/bin/activate"

if [ "$MODE" = "npm" ]; then
  BIN="$TRAINBENCH_NPM_PREFIX/bin/trainbench"
  if [ ! -x "$BIN" ]; then
    err "未找到 TrainBench：$BIN；请先运行 install_trainbench.sh --mode npm。"
    exit 1
  fi
  info "TrainBench（npm）启动中；预期地址 http://${HOST}:${PORT}（以启动日志为准）"
  cd "$REPO_DIR"
  exec "$BIN"
else
  if [ ! -d "$TRAINBENCH_SRC/webui" ]; then
    err "未找到源码目录：$TRAINBENCH_SRC/webui；请先运行 install_trainbench.sh --mode source。"
    exit 1
  fi
  info "TrainBench（源码）启动中：http://${HOST}:${PORT}"
  cd "$TRAINBENCH_SRC/webui"
  exec npm run dev -- --host "$HOST" --port "$PORT"
fi
