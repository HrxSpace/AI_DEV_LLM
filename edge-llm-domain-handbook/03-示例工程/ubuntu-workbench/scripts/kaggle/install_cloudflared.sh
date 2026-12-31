#!/usr/bin/env bash
# 安装 cloudflared 到用户目录（不需要 sudo；适合 Kaggle）。
# 用法：bash scripts/kaggle/install_cloudflared.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

BIN_DIR="$EDGE_HOME/bin"
BIN="$BIN_DIR/cloudflared"
mkdir -p "$BIN_DIR"
if [ -x "$BIN" ] && [ "${FORCE_CLOUDFLARED:-0}" != "1" ]; then
  ok "cloudflared 已存在：$("$BIN" --version 2>&1 | head -n 1)"
  exit 0
fi

case "$(uname -m)" in
  x86_64|amd64) ARCH="amd64" ;;
  aarch64|arm64) ARCH="arm64" ;;
  *) err "不支持的架构：$(uname -m)"; exit 1 ;;
esac
URL="${CLOUDFLARED_URL:-https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-${ARCH}}"
info "下载 cloudflared：$URL"
curl -fL --no-progress-meter --retry 3 --retry-delay 2 -o "$BIN.tmp" "$URL"
chmod +x "$BIN.tmp"
mv "$BIN.tmp" "$BIN"
"$BIN" --version
ok "cloudflared 已安装：$BIN"
