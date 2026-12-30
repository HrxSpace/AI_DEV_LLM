#!/usr/bin/env bash
# 安装 Ubuntu 基础系统依赖；可选 Docker。不会安装 NVIDIA 驱动或 CUDA。
# 用法：bash scripts/install_prereqs.sh [--with-docker]
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=common.sh
. "$SCRIPT_DIR/common.sh"

WITH_DOCKER=0
for arg in "$@"; do
  case "$arg" in
    --with-docker) WITH_DOCKER=1 ;;
    -h|--help) echo "用法：bash scripts/install_prereqs.sh [--with-docker]"; exit 0 ;;
    *) echo "未知参数：$arg" >&2; exit 2 ;;
  esac
done

if ! is_ubuntu; then
  err "本脚本只支持 Ubuntu 22.04/24.04；当前不是 Ubuntu。"
  exit 1
fi
if [ -z "$SUDO" ]; then info "以 root 运行。"; else info "将使用 sudo 安装系统包（会提示输入密码）。"; fi

section "apt 更新与基础包"
$SUDO apt-get update
$SUDO apt-get install -y --no-install-recommends \
  ca-certificates curl git build-essential python3 python3-venv python3-pip \
  libssl-dev pkg-config cmake ninja-build jq

if [ "$WITH_DOCKER" -eq 1 ]; then
  section "Docker（可选）"
  if $SUDO apt-get install -y docker.io docker-compose-v2 2>/dev/null; then
    ok "已安装 docker.io + docker-compose-v2。"
  else
    warn "docker-compose-v2 不可用，尝试 docker-compose-plugin。"
    $SUDO apt-get install -y docker.io docker-compose-plugin
  fi
  $SUDO systemctl enable --now docker 2>/dev/null || warn "无法通过 systemctl 启动 docker；请检查系统。"
  if id -nG "$USER" | grep -qw docker; then
    ok "当前用户已在 docker 组。"
  else
    $SUDO usermod -aG docker "$USER" || true
    warn "已把 $USER 加入 docker 组；需要重新登录（或 newgrp docker）后生效。"
  fi
fi

section "NVIDIA 驱动提示"
if have nvidia-smi; then
  ok "检测到 nvidia-smi：$(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader | head -n 1)"
else
  warn "未检测到 NVIDIA GPU/驱动。本脚本不自动安装驱动（不同显卡/内核差异大）。"
  echo "  Ubuntu 可在“附加驱动”中选择 NVIDIA 驱动，或按 NVIDIA 官方文档安装；装完重启后确认 nvidia-smi。"
  echo "  若只用 CPU/云 GPU，可跳过；Advisor/Packs 的 core+advisor 不需要 GPU。"
fi

section "完成"
printf "python3: %s\n" "$(python3 --version 2>&1)"
printf "git: %s | curl: %s\n" "$(git --version 2>&1)" "$(curl --version 2>&1 | head -n 1)"
if have docker; then printf "docker: %s\n" "$(docker --version 2>&1)"; fi
ok "基础依赖完成。下一步：安装 Python 能力包（core、advisor、train-cuda 等）。"
