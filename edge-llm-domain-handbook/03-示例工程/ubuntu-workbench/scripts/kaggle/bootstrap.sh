#!/usr/bin/env bash
# Kaggle 一键引导：检查 → 安装能力包 → 安装用户级 Node/TrainBench → 启动服务 → 可选 Tunnel。
# 前提：已在 Kaggle 克隆本仓库（AI_DEV_LLM），并进入 03-示例工程/ubuntu-workbench。
# 用法：bash scripts/kaggle/bootstrap.sh [--dry-run] [--skip-check] [--skip-train] [--tunnel none|quick|named] [--workbench-host HOST]
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# pip --user 安装的 virtualenv 常在 ~/.local/bin；加入 PATH，避免 “not on PATH” 警告
export PATH="$HOME/.local/bin:$PATH"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

DRY_RUN=0
SKIP_CHECK=0
SKIP_TRAIN=0
TUNNEL_MODE="${TUNNEL_MODE:-none}"
WORKBENCH_HOST="${WORKBENCH_HOST:-}"
NODE_VERSION="${NODE_VERSION:-22.14.0}"
PORT="${PORT:-3000}"
ADVISOR_PORT="${ADVISOR_PORT:-8765}"
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=1; shift ;;
    --skip-check) SKIP_CHECK=1; shift ;;
    --skip-train) SKIP_TRAIN=1; shift ;;
    --tunnel) TUNNEL_MODE="${2:-none}"; shift 2 ;;
    --workbench-host) WORKBENCH_HOST="${2:-}"; shift 2 ;;
    -h|--help) echo "用法：bash scripts/kaggle/bootstrap.sh [--dry-run] [--skip-check] [--skip-train] [--tunnel none|quick|named] [--workbench-host HOST]"; exit 0 ;;
    *) echo "未知参数：$1" >&2; exit 2 ;;
  esac
done
case "$TUNNEL_MODE" in none|quick|named) ;; *) err "tunnel 只能是 none/quick/named"; exit 2 ;; esac
if [ "$TUNNEL_MODE" = "named" ] && [ -z "${CF_TUNNEL_TOKEN:-}" ]; then
  err "TUNNEL_MODE=named 需要 CF_TUNNEL_TOKEN（Kaggle Secrets）。"
  exit 1
fi

PACKS="core,advisor"
if [ "$SKIP_TRAIN" -eq 0 ]; then PACKS="$PACKS,train-kaggle"; fi

run() {
  echo "+ $*"
  if [ "$DRY_RUN" -eq 0 ]; then "$@"; fi
}

section "0. 环境"
echo "repo: $REPO_DIR"
echo "EDGE_HOME: $EDGE_HOME"
echo "packs: $PACKS"
echo "tunnel: $TUNNEL_MODE"
echo "dry-run: $DRY_RUN"

if [ "$DRY_RUN" -eq 1 ]; then
  section "Dry-run 计划"
  [ "$SKIP_CHECK" -eq 1 ] || echo "+ bash $SCRIPT_DIR/check_kaggle.sh"
  echo "+ python3 packs/packctl.py plan --packs $PACKS"
  echo "+ python3 packs/packctl.py install --packs $PACKS --execute --yes --skip-apt"
  [ "$SKIP_TRAIN" -eq 1 ] || echo "+ bash $SCRIPT_DIR/patch_train_kaggle_runtime.sh"
  echo "+ (缺 Node 时) 下载 Node v$NODE_VERSION 到 $EDGE_HOME/node"
  echo "+ NPM_CONFIG_UPDATE_NOTIFIER=false npm install -g --prefix $TRAINBENCH_NPM_PREFIX --no-fund --no-audit $TRAINBENCH_NPM_SPEC"
  [ "$TUNNEL_MODE" = "none" ] || echo "+ bash $SCRIPT_DIR/install_cloudflared.sh"
  echo "+ bash $SCRIPT_DIR/start_all.sh --tunnel $TUNNEL_MODE --workbench-host $WORKBENCH_HOST"
  if [ "$TUNNEL_MODE" = "named" ]; then echo "+ bash $SCRIPT_DIR/healthcheck.sh"; else echo "+ bash $SCRIPT_DIR/healthcheck.sh --skip-tunnel"; fi
  exit 0
fi

if [ "$SKIP_CHECK" -eq 0 ]; then
  section "1. Kaggle 检查"
  bash "$SCRIPT_DIR/check_kaggle.sh"
fi

section "2. 安装能力包"
cd "$REPO_DIR"
# Kaggle 系统 sitecustomize 依赖 wrapt 但未预装；用户级补上，避免每次启动 Python 都打印
# “Error in sitecustomize ... No module named 'wrapt'”。失败不阻塞（只是噪音）。
if ! python3 -c 'import wrapt' >/dev/null 2>&1; then
  if python3 -m pip --version >/dev/null 2>&1; then
    info "安装用户级 wrapt（消除 Kaggle sitecustomize 的 ModuleNotFoundError 噪音）..."
    if ! wrapt_out="$(python3 -m pip install --user --break-system-packages --no-warn-script-location wrapt 2>&1)"; then
      wrapt_out="$(python3 -m pip install --user --no-warn-script-location wrapt 2>&1)" || {
        warn "wrapt 安装失败（非阻塞）；sitecustomize 提示可忽略。"
        printf '%s\n' "$wrapt_out" | tail -n 5
      }
    fi
  fi
fi
if ! python3 -c 'import ensurepip' >/dev/null 2>&1 && ! python3 -m virtualenv --version >/dev/null 2>&1; then
  if python3 -m pip --version >/dev/null 2>&1; then
    info "ensurepip 不可用，安装用户级 virtualenv 作为兜底（Kaggle 常见）。"
    python3 -m pip install --user --break-system-packages --no-warn-script-location virtualenv || \
      python3 -m pip install --user --no-warn-script-location virtualenv
  else
    err "缺少 ensurepip 且 python3 -m pip 不可用；请先安装 python3-venv 或 pip，再重试。"
    exit 1
  fi
fi
python3 packs/packctl.py plan --packs "$PACKS"
python3 packs/packctl.py install --packs "$PACKS" --execute --yes --skip-apt
if [ "$SKIP_TRAIN" -eq 0 ]; then
  bash "$SCRIPT_DIR/patch_train_kaggle_runtime.sh"
fi

section "3. Node.js / TrainBench"
if have node && node -e 'const v=process.versions.node.split(".").map(Number); process.exit(v[0]>=18 ? 0 : 1)' >/dev/null 2>&1; then
  ok "使用已有 Node $(node --version)"
else
  case "$(uname -m)" in
    x86_64|amd64) NODE_ARCH="x64" ;;
    aarch64|arm64) NODE_ARCH="arm64" ;;
    *) err "不支持的架构：$(uname -m)"; exit 1 ;;
  esac
  NODE_DIR="$EDGE_HOME/node"
  NODE_TAR="$STATE_DIR/node-v${NODE_VERSION}-linux-${NODE_ARCH}.tar.xz"
  mkdir -p "$NODE_DIR"
  if [ ! -x "$NODE_DIR/bin/node" ]; then
    info "下载 Node v${NODE_VERSION}（${NODE_ARCH}）到 $NODE_DIR"
    curl -fL --no-progress-meter --retry 3 "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-${NODE_ARCH}.tar.xz" -o "$NODE_TAR"
    tar -xJf "$NODE_TAR" -C "$NODE_DIR" --strip-components=1
    rm -f "$NODE_TAR"
  fi
  export PATH="$NODE_DIR/bin:$PATH"
  ok "Node $(node --version) / npm $(npm --version)"
fi
if [ "${TRAINBENCH_SKIP_NPM:-0}" != "1" ]; then
  mkdir -p "$TRAINBENCH_NPM_PREFIX"
  NPM_CONFIG_UPDATE_NOTIFIER=false npm install -g --prefix "$TRAINBENCH_NPM_PREFIX" \
    --no-fund --no-audit "$TRAINBENCH_NPM_SPEC"
fi
if [ ! -x "$TRAINBENCH_NPM_PREFIX/bin/trainbench" ]; then
  err "未找到 $TRAINBENCH_NPM_PREFIX/bin/trainbench；npm 安装失败。"
  exit 1
fi
ok "TrainBench 可执行：$TRAINBENCH_NPM_PREFIX/bin/trainbench"
bash "$SCRIPT_DIR/patch_trainbench_vite.sh"

section "4. Cloudflare Tunnel"
if [ "$TUNNEL_MODE" != "none" ]; then
  bash "$SCRIPT_DIR/install_cloudflared.sh"
fi

section "5. 启动服务"
bash "$SCRIPT_DIR/start_all.sh" --tunnel "$TUNNEL_MODE" --workbench-host "$WORKBENCH_HOST"
if [ "$TUNNEL_MODE" = "named" ]; then
  WORKBENCH_HOST="$WORKBENCH_HOST" bash "$SCRIPT_DIR/healthcheck.sh" || true
else
  bash "$SCRIPT_DIR/healthcheck.sh" --skip-tunnel || true
fi

section "完成"
echo "Advisor: http://127.0.0.1:${ADVISOR_PORT:-8765}"
echo "TrainBench: http://127.0.0.1:${PORT:-3000}"
echo "日志: $STATE_DIR/logs"
if [ "$TUNNEL_MODE" = "named" ]; then
  echo "Named Tunnel 已启动；公网地址：https://${WORKBENCH_HOST:-<workbench-host>}"
  warn "请确认 Cloudflare Zero Trust → Access 已给 ${WORKBENCH_HOST:-workbench.<domain>} 配置策略；未配置时 TrainBench 公网可直接访问，风险很高。"
elif [ "$TUNNEL_MODE" = "quick" ]; then
  echo "Quick Tunnel URL 见 $STATE_DIR/logs/cloudflared-quick.log；仅用于临时验证。"
else
  echo "未启动公网隧道；可在确认后重新运行 start_all.sh --tunnel named/quick。"
fi
echo "停止：bash scripts/kaggle/stop_all.sh"
