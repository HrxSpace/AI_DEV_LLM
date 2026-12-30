#!/usr/bin/env bash
# 安装并启用 systemd --user 单元。默认路径为 $HOME/edge-workbench/ubuntu-workbench。
# 用法：bash scripts/install_systemd.sh [--start]
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=common.sh
. "$SCRIPT_DIR/common.sh"

START=0
for arg in "$@"; do
  case "$arg" in
    --start) START=1 ;;
    -h|--help) echo "用法：bash scripts/install_systemd.sh [--start]"; exit 0 ;;
    *) echo "未知参数：$arg" >&2; exit 2 ;;
  esac
done

if [ "$EDGE_HOME" != "$HOME/edge-workbench" ]; then
  warn "systemd 单元使用 %h/edge-workbench 固定路径；当前 EDGE_HOME=$EDGE_HOME。"
  echo "若使用自定义 EDGE_HOME，请手工把单元中的 %h/edge-workbench 替换为实际路径后再安装。"
  exit 1
fi
if ! have systemctl; then
  err "未找到 systemctl；请直接用 scripts/start_advisor.sh / start_trainbench.sh 前台运行。"
  exit 1
fi

TARGET="$EDGE_HOME/ubuntu-workbench"
if [ "$(readlink -f "$REPO_DIR")" != "$(readlink -f "$TARGET" 2>/dev/null || true)" ]; then
  if [ ! -d "$TARGET" ]; then
    mkdir -p "$TARGET"
    cp -a "$REPO_DIR/." "$TARGET/"
    ok "已把启动工程复制到 $TARGET"
  else
    warn "$TARGET 已存在；不覆盖。systemd 将使用该目录，请确认它是最新版本。"
  fi
fi
if [ ! -x "$TARGET/scripts/start_advisor.sh" ]; then
  err "$TARGET/scripts/start_advisor.sh 不存在或不可执行；请先复制工程。"
  exit 1
fi
chmod +x "$TARGET"/scripts/*.sh 2>/dev/null || true

UNIT_DIR="$HOME/.config/systemd/user"
mkdir -p "$UNIT_DIR"
cp "$TARGET/scripts/systemd/edge-advisor.service" "$UNIT_DIR/"
cp "$TARGET/scripts/systemd/edge-trainbench.service" "$UNIT_DIR/"
systemctl --user daemon-reload
systemctl --user enable edge-advisor.service edge-trainbench.service
ok "已安装并 enable：edge-advisor.service、edge-trainbench.service"
if [ "$START" -eq 1 ]; then
  systemctl --user restart edge-advisor.service edge-trainbench.service
  ok "已启动。查看状态：systemctl --user status edge-advisor edge-trainbench"
else
  echo "启动：systemctl --user start edge-advisor edge-trainbench"
fi
echo "开机自启（未登录时也运行）：loginctl enable-linger $USER"
echo "日志：journalctl --user -u edge-advisor -f / journalctl --user -u edge-trainbench -f"
echo "注意：启动前请先安装 core,advisor,train-cuda（或 train-client）能力包与 TrainBench。"
