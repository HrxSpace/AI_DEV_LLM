#!/usr/bin/env bash
# 启动 Advisor / TrainBench，可选启动 Cloudflare Tunnel。用于 Kaggle（无 systemd）或本地无 systemd 环境。
# 用法：bash scripts/kaggle/start_all.sh [--no-advisor] [--no-trainbench] [--tunnel none|quick|named] [--workbench-host HOST]
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

START_ADVISOR=1
START_TRAINBENCH=1
TUNNEL_MODE="${TUNNEL_MODE:-none}"
WORKBENCH_HOST="${WORKBENCH_HOST:-}"
PORT="${PORT:-3000}"
ADVISOR_PORT="${ADVISOR_PORT:-8765}"
while [ $# -gt 0 ]; do
  case "$1" in
    --no-advisor) START_ADVISOR=0; shift ;;
    --no-trainbench) START_TRAINBENCH=0; shift ;;
    --tunnel) TUNNEL_MODE="${2:-}"; shift 2 ;;
    --workbench-host) WORKBENCH_HOST="${2:-}"; shift 2 ;;
    --port) PORT="${2:-3000}"; shift 2 ;;
    --advisor-port) ADVISOR_PORT="${2:-8765}"; shift 2 ;;
    -h|--help) echo "用法：bash scripts/kaggle/start_all.sh [--no-advisor] [--no-trainbench] [--tunnel none|quick|named] [--workbench-host HOST]"; exit 0 ;;
    *) echo "未知参数：$1" >&2; exit 2 ;;
  esac
done

LOG_DIR="$STATE_DIR/logs"
PID_DIR="$STATE_DIR/pids"
mkdir -p "$LOG_DIR" "$PID_DIR"
if [ -d "$EDGE_HOME/node/bin" ]; then export PATH="$EDGE_HOME/node/bin:$PATH"; fi

FAIL=0

section "Advisor"
if [ "$START_ADVISOR" -eq 1 ]; then
  if curl -fsS --max-time 2 "http://127.0.0.1:${ADVISOR_PORT}/health" >/dev/null 2>&1; then
    ok "Advisor 已在运行：http://127.0.0.1:${ADVISOR_PORT}"
  elif [ ! -x "$CORE_VENV/bin/python" ]; then
    warn "未找到 $CORE_VENV；跳过 Advisor（先安装 core,advisor 能力包）。"
    FAIL=1
  else
    ( cd "$REPO_DIR" && ADVISOR_HOST=127.0.0.1 ADVISOR_PORT="$ADVISOR_PORT" exec "$CORE_VENV/bin/python" advisor/app.py ) > "$LOG_DIR/advisor.log" 2>&1 &
    echo $! > "$PID_DIR/advisor.pid"
    for _ in $(seq 1 30); do
      if curl -fsS --max-time 2 "http://127.0.0.1:${ADVISOR_PORT}/health" >/dev/null 2>&1; then break; fi
      sleep 0.5
    done
    if curl -fsS --max-time 2 "http://127.0.0.1:${ADVISOR_PORT}/health" >/dev/null 2>&1; then
      ok "Advisor 已启动：http://127.0.0.1:${ADVISOR_PORT}（日志 $LOG_DIR/advisor.log）"
    else
      warn "Advisor 未在预期时间内就绪；查看 $LOG_DIR/advisor.log"
      FAIL=1
    fi
  fi
else
  info "跳过 Advisor。"
fi

section "TrainBench"
if [ "$START_TRAINBENCH" -eq 1 ]; then
  PY_ENV=""
  for cand in "$TRAIN_KAGGLE_VENV" "$TRAIN_VENV" "$TRAIN_CLIENT_VENV"; do
    if [ -x "$cand/bin/python" ]; then PY_ENV="$cand"; break; fi
  done
  TB_BIN="$TRAINBENCH_NPM_PREFIX/bin/trainbench"
  if [ -z "$PY_ENV" ]; then
    warn "未找到训练 venv（train-kaggle/train-cuda/train-client）；跳过 TrainBench。"
    FAIL=1
  elif [ ! -x "$TB_BIN" ]; then
    warn "未找到 TrainBench：$TB_BIN；先运行 install_trainbench.sh 或 bootstrap.sh。"
    FAIL=1
  else
    export TRAINBENCH_HOME SWIFT_PYTHON="$PY_ENV/bin/python" USE_SWIFT_V5=1 HOST=127.0.0.1 PORT="$PORT"
    if [ "$TUNNEL_MODE" = "quick" ] && [ -z "${TRAINBENCH_ALLOWED_HOSTS:-}" ]; then
      export TRAINBENCH_ALLOWED_HOSTS="true"
      warn "Quick Tunnel 的 Host 未知，TrainBench 临时允许所有 Host（TRAINBENCH_ALLOWED_HOSTS=true；仅用于短期验证，不要长期暴露）。"
    elif [ -n "$WORKBENCH_HOST" ]; then
      export TRAINBENCH_ALLOWED_HOSTS="localhost,127.0.0.1,${WORKBENCH_HOST}"
    else
      export TRAINBENCH_ALLOWED_HOSTS="${TRAINBENCH_ALLOWED_HOSTS:-localhost,127.0.0.1}"
    fi
    ( cd "$REPO_DIR" && exec "$TB_BIN" ) > "$LOG_DIR/trainbench.log" 2>&1 &
    echo $! > "$PID_DIR/trainbench.pid"
    for _ in $(seq 1 60); do
      if curl -fsS --max-time 2 "http://127.0.0.1:${PORT}/" >/dev/null 2>&1; then break; fi
      sleep 0.5
    done
    if curl -fsS --max-time 2 "http://127.0.0.1:${PORT}/" >/dev/null 2>&1; then
      ok "TrainBench 已启动：http://127.0.0.1:${PORT}（日志 $LOG_DIR/trainbench.log）"
    else
      warn "TrainBench 未在预期时间内就绪；查看 $LOG_DIR/trainbench.log"
      tail -n 15 "$LOG_DIR/trainbench.log" 2>/dev/null || true
      FAIL=1
    fi
  fi
else
  info "跳过 TrainBench。"
fi

section "Cloudflare Tunnel"
if [ "$TUNNEL_MODE" != "none" ]; then
  if [ "$TUNNEL_MODE" = "named" ] && [ -z "${CF_TUNNEL_TOKEN:-}" ]; then
    warn "TUNNEL_MODE=named 但未设置 CF_TUNNEL_TOKEN；跳过隧道。"
    FAIL=1
  else
    TUNNEL_MODE="$TUNNEL_MODE" WORKBENCH_HOST="$WORKBENCH_HOST" PORT="$PORT" ADVISOR_PORT="$ADVISOR_PORT" \
      bash "$SCRIPT_DIR/start_cloudflared.sh" || FAIL=1
  fi
else
  info "未启动隧道（--tunnel none）。"
fi
if [ "$TUNNEL_MODE" = "named" ] && [ -n "${WORKBENCH_HOST:-}" ]; then
  sleep 2
  bash "$SCRIPT_DIR/check_access.sh" "$WORKBENCH_HOST" || true
fi

section "日志与 PID"
printf "logs: %s\npids: %s\n" "$LOG_DIR" "$PID_DIR"
if [ "$FAIL" -eq 0 ]; then
  ok "启动完成。"
  exit 0
else
  warn "启动完成但有失败/跳过项；查看上面的日志与错误。"
  exit 1
fi
