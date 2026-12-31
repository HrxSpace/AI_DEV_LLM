#!/usr/bin/env bash
# 安装 TrainBench（npm 包或源码模式）及 Node.js。不会安装 ms-swift；ms-swift 由能力包 train-cuda/train-client 提供。
# 用法：bash scripts/install_trainbench.sh [--mode npm|source] [--ref main] [--skip-node]
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=common.sh
. "$SCRIPT_DIR/common.sh"

MODE="npm"
REF="main"
SKIP_NODE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --mode) MODE="${2:-}"; shift 2 ;;
    --ref) REF="${2:-}"; shift 2 ;;
    --skip-node) SKIP_NODE=1; shift ;;
    -h|--help) echo "用法：bash scripts/install_trainbench.sh [--mode npm|source] [--ref main] [--skip-node]"; exit 0 ;;
    *) echo "未知参数：$1" >&2; exit 2 ;;
  esac
done
case "$MODE" in npm|source) ;; *) err "mode 只能是 npm 或 source"; exit 2 ;; esac

section "检查训练 Python 环境"
PY_ENV=""
for cand in "$TRAIN_KAGGLE_VENV" "$TRAIN_VENV" "$TRAIN_CLIENT_VENV"; do
  if [ -x "$cand/bin/python" ]; then PY_ENV="$cand"; break; fi
done
if [ -z "$PY_ENV" ]; then
  err "未找到训练 venv：$TRAIN_KAGGLE_VENV / $TRAIN_VENV / $TRAIN_CLIENT_VENV"
  echo "请先安装能力包（需要 GPU 训练机）："
  echo "  python3 packs/packctl.py plan --packs core,train-cuda"
  echo "  python3 packs/packctl.py install --packs core,train-cuda --execute --yes"
  echo "Kaggle（2×T4）请用："
  echo "  python3 packs/packctl.py install --packs core,advisor,train-kaggle --execute --yes --skip-apt"
  echo "或仅远程训练："
  echo "  python3 packs/packctl.py install --packs core,train-client --execute --yes"
  exit 1
fi
if ! "$PY_ENV/bin/python" -c "import swift, importlib.metadata as m; print('ms-swift', m.version('ms-swift'))" >/dev/null 2>&1; then
  warn "训练 venv 中未检测到可导入的 ms-swift；TrainBench 启动时会再次检查并可能拒绝启动。"
  echo "请确认 train-kaggle/train-cuda/train-client 包的 pip 步骤成功，或按 ms-swift 5 官方文档安装。"
else
  ok "$("$PY_ENV/bin/python" -c "import importlib.metadata as m; print('ms-swift ' + m.version('ms-swift'))")"
fi

section "Node.js / npm"
NODE_OK=0
if have node; then
  NODE_V="$(node --version 2>/dev/null || echo v0)"
  if node -e 'const v=process.versions.node.split(".").map(Number); process.exit(v[0]>=18 ? 0 : 1)'; then NODE_OK=1; fi
fi
if [ "$NODE_OK" -eq 1 ]; then
  ok "Node $(node --version) / npm $(npm --version)"
elif [ "$SKIP_NODE" -eq 1 ]; then
  err "Node >=18 不可用，且指定了 --skip-node；请手工安装 Node 18+ 后重试。"
  exit 1
else
  warn "未找到 Node >=18，尝试用 NodeSource 安装 Node 22（需要 sudo 与网络）。"
  if ! have curl; then err "缺少 curl；先运行 install_prereqs.sh。"; exit 1; fi
  $SUDO bash -c 'curl -fsSL https://deb.nodesource.com/setup_22.x | bash -'
  $SUDO apt-get install -y nodejs
  ok "Node $(node --version) / npm $(npm --version)"
fi

section "安装 TrainBench（$MODE）"
if [ "$MODE" = "npm" ]; then
  mkdir -p "$TRAINBENCH_NPM_PREFIX"
  # 默认安装固定版本（common.sh 的 TRAINBENCH_NPM_SPEC），可用同名环境变量覆盖。
  NPM_CONFIG_UPDATE_NOTIFIER=false npm install -g --prefix "$TRAINBENCH_NPM_PREFIX" \
    --no-fund --no-audit "$TRAINBENCH_NPM_SPEC"
  BIN="$TRAINBENCH_NPM_PREFIX/bin/trainbench"
  if [ ! -x "$BIN" ]; then
    err "未找到 $BIN；npm 全局安装可能失败。检查 npm 输出或改用 --mode source。"
    exit 1
  fi
  ok "已安装 TrainBench：$BIN"
  "$BIN" --help >/dev/null 2>&1 || true
else
  if [ ! -d "$TRAINBENCH_SRC/.git" ]; then
    mkdir -p "$(dirname "$TRAINBENCH_SRC")"
    git clone --depth 1 --branch "$REF" https://github.com/modelscope/trainbench.git "$TRAINBENCH_SRC"
  else
    info "已存在源码目录：$TRAINBENCH_SRC；尝试 fast-forward 更新。"
    git -C "$TRAINBENCH_SRC" fetch --depth 1 origin "$REF"
    git -C "$TRAINBENCH_SRC" checkout -q FETCH_HEAD || warn "源码更新失败，继续使用现有目录。"
  fi
  cd "$TRAINBENCH_SRC/webui"
  if [ -f package-lock.json ]; then npm ci; else npm install; fi
  ok "源码模式依赖安装完成：$TRAINBENCH_SRC/webui"
fi

section "下一步"
echo "1) 检查训练环境： $PY_ENV/bin/python -c 'import swift; print(\"ok\")'"
echo "2) 启动：bash scripts/start_trainbench.sh --mode $MODE"
echo "3) 打开启动日志打印的地址（默认尝试 127.0.0.1:3000）。"
echo "注意：TrainBench 是单用户本地工作台，不要直接暴露到不可信网络；远程访问请用 SSH 隧道或反向代理 + 认证。"
