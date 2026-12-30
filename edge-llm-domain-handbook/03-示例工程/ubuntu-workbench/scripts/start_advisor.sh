#!/usr/bin/env bash
# 启动 Advisor（前台；systemd 使用同一脚本）。
# 用法：bash scripts/start_advisor.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=common.sh
. "$SCRIPT_DIR/common.sh"

if [ ! -x "$CORE_VENV/bin/python" ]; then
  err "未找到 Advisor venv：$CORE_VENV"
  echo "请先运行：python3 packs/packctl.py install --packs core,advisor --execute --yes"
  exit 1
fi
if ! "$CORE_VENV/bin/python" -c "import fastapi, uvicorn, yaml" >/dev/null 2>&1; then
  err "Advisor 依赖不完整（fastapi/uvicorn/PyYAML）；请安装 advisor 能力包。"
  exit 1
fi

export ADVISOR_HOST="${ADVISOR_HOST:-127.0.0.1}"
export ADVISOR_PORT="${ADVISOR_PORT:-8765}"
cd "$REPO_DIR"
info "Advisor: http://${ADVISOR_HOST}:${ADVISOR_PORT}  （API 文档 /docs）"
exec "$CORE_VENV/bin/python" advisor/app.py
