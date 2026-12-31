#!/usr/bin/env bash
# 检查公网 Host 是否受 Cloudflare Access 保护。
# 用法：bash scripts/kaggle/check_access.sh [host]
# 退出码：0 = 检测到 Access 或无法自动判定；1 = 可公开访问/无法连接。
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

HOST="${1:-${WORKBENCH_HOST:-}}"
if [ -z "$HOST" ]; then
  err "用法：bash scripts/kaggle/check_access.sh <host>（或设置 WORKBENCH_HOST）"
  exit 2
fi
URL="https://${HOST}/"
headers="$(curl -sS -m 15 -D - -o /dev/null "$URL" 2>/dev/null || true)"
if [ -z "$headers" ]; then
  warn "无法访问 $URL；隧道可能尚未就绪、域名未解析或网络受限。"
  exit 1
fi
status="$(printf '%s\n' "$headers" | head -n 1 | awk '{print $2}')"
if printf '%s' "$headers" | grep -qiE 'cloudflareaccess\.com|cf-access|cf-authorization'; then
  ok "检测到 Cloudflare Access（HTTP ${status}）；${HOST} 已受保护。"
elif [ "$status" = "200" ]; then
  warn "HTTP 200 且未检测到 Access 跳转：${HOST} 目前公网可直接访问！"
  echo "请到 Cloudflare Zero Trust → Access → Applications 为该 Host 添加 Self-hosted 应用和 Allow 策略。"
  exit 1
else
  info "HTTP ${status}；未自动识别为 Access 跳转，请人工确认 Cloudflare Access 策略。"
fi
