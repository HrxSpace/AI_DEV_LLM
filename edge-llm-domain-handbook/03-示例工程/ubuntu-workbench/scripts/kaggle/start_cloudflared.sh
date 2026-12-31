#!/usr/bin/env bash
# 启动 Cloudflare Tunnel（Named 或 Quick）。
# 用法：
#   TUNNEL_MODE=named CF_TUNNEL_TOKEN=... bash scripts/kaggle/start_cloudflared.sh
#   TUNNEL_MODE=quick TUNNEL_TARGET_PORT=3000 bash scripts/kaggle/start_cloudflared.sh
# 说明：Quick Tunnel 的 URL 每次重启变化；Named Tunnel 需要 Cloudflare 账号/域名/token。
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

CF_BIN="${CLOUDFLARED_BIN:-$EDGE_HOME/bin/cloudflared}"
if [ ! -x "$CF_BIN" ]; then
  err "未找到 cloudflared：$CF_BIN"
  echo "请先运行：bash scripts/kaggle/install_cloudflared.sh"
  exit 1
fi
LOG_DIR="$STATE_DIR/logs"
PID_DIR="$STATE_DIR/pids"
mkdir -p "$LOG_DIR" "$PID_DIR"
PID_FILE="$PID_DIR/cloudflared.pid"
if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE" 2>/dev/null)" 2>/dev/null; then
  warn "cloudflared 已在运行（PID $(cat "$PID_FILE")）；先运行 stop_all.sh 或手工停止。"
  exit 0
fi

MODE="${TUNNEL_MODE:-auto}"
if [ "$MODE" = "auto" ]; then
  if [ -n "${CF_TUNNEL_TOKEN:-}" ]; then MODE="named"; else MODE="quick"; fi
fi

if [ "$MODE" = "named" ]; then
  if [ -z "${CF_TUNNEL_TOKEN:-}" ]; then
    err "TUNNEL_MODE=named 需要 CF_TUNNEL_TOKEN（Kaggle Secrets 或环境变量）。"
    exit 1
  fi
  case "$CF_TUNNEL_TOKEN" in
    eyJ*) ;;
    *)
      err "CF_TUNNEL_TOKEN 格式不对：应为 eyJ... 开头的一整串 token，不要包含 'cloudflared.exe service install' 或空格。"
      exit 1
      ;;
  esac
  if printf '%s' "$CF_TUNNEL_TOKEN" | grep -q '[[:space:]]'; then
    err "CF_TUNNEL_TOKEN 含空格/换行；请只保留 token 本身。"
    exit 1
  fi
  LOG="$LOG_DIR/cloudflared-named.log"
  # token 会出现在进程参数中；单用户 Kaggle 会话可接受，但不要写入仓库/日志。
  if have setsid; then
    nohup setsid "$CF_BIN" tunnel run --token "$CF_TUNNEL_TOKEN" > "$LOG" 2>&1 < /dev/null &
  else
    nohup "$CF_BIN" tunnel run --token "$CF_TUNNEL_TOKEN" > "$LOG" 2>&1 < /dev/null &
  fi
  echo $! > "$PID_FILE"
  connected=0
  for _ in $(seq 1 20); do
    if ! kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then break; fi
    if grep -q "Registered tunnel connection" "$LOG" 2>/dev/null; then connected=1; break; fi
    sleep 1
  done
  if kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    if [ "$connected" -eq 1 ]; then
      ok "Named Tunnel 已连接（PID $(cat "$PID_FILE")）。"
    else
      warn "Named Tunnel 进程存活，但 20 秒内未看到 Registered tunnel connection；请查看日志：$LOG"
    fi
    echo "日志：$LOG"
    if [ -n "${WORKBENCH_HOST:-}" ]; then
      echo "公网地址：https://${WORKBENCH_HOST}（Public Hostname 需指向 http://127.0.0.1:${PORT:-3000}）"
    else
      echo "请确认已配置：workbench.<你的域名> → http://127.0.0.1:${PORT:-3000}；advisor.<你的域名> → http://127.0.0.1:${ADVISOR_PORT:-8765}"
    fi
    warn "请在 Cloudflare Zero Trust → Access 给 ${WORKBENCH_HOST:-workbench.<域名>} 加策略；未配置时 TrainBench 公网可直接访问。"
  else
    err "Named Tunnel 启动失败；查看日志：$LOG"
    tail -n 30 "$LOG" || true
    exit 1
  fi
elif [ "$MODE" = "quick" ]; then
  TARGET_PORT="${TUNNEL_TARGET_PORT:-${PORT:-3000}}"
  LOG="$LOG_DIR/cloudflared-quick.log"
  info "启动 Quick Tunnel：http://127.0.0.1:${TARGET_PORT}（URL 每次变化，仅用于临时验证）"
  if have setsid; then
    nohup setsid "$CF_BIN" tunnel --url "http://127.0.0.1:${TARGET_PORT}" --protocol http2 > "$LOG" 2>&1 < /dev/null &
  else
    nohup "$CF_BIN" tunnel --url "http://127.0.0.1:${TARGET_PORT}" --protocol http2 > "$LOG" 2>&1 < /dev/null &
  fi
  echo $! > "$PID_FILE"
  URL=""
  for _ in $(seq 1 30); do
    URL="$(grep -oE 'https://[a-zA-Z0-9.-]+\.trycloudflare\.com' "$LOG" 2>/dev/null | head -n 1 || true)"
    if [ -n "$URL" ]; then break; fi
    sleep 1
  done
  if [ -n "$URL" ]; then
    ok "Quick Tunnel：$URL"
    echo "注意：Quick Tunnel 没有 Cloudflare Access 保护；只用于临时验证，不要长期暴露 TrainBench。"
    echo "TrainBench 需要允许该 Host（bootstrap/start_all 在 quick 模式下会设置 TRAINBENCH_ALLOWED_HOSTS=true）。"
  else
    warn "未在日志中找到 trycloudflare URL；查看日志：$LOG"
    tail -n 30 "$LOG" || true
  fi
else
  err "未知 TUNNEL_MODE=$MODE（可用：named / quick / auto）"
  exit 2
fi
