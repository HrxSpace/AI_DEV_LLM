#!/usr/bin/env bash
# Ubuntu 单机环境体检：只读检查，不安装任何东西。
# 用法：bash scripts/check_ubuntu.sh
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=common.sh
. "$SCRIPT_DIR/common.sh"

FAIL=0
WARN=0
pass() { ok "$*"; }
fail() { err "$*"; FAIL=$((FAIL + 1)); }
note() { warn "$*"; WARN=$((WARN + 1)); }

section "系统与权限"
if is_ubuntu; then
  pass "Ubuntu：$(. /etc/os-release && printf '%s' "${PRETTY_NAME:-unknown}")"
else
  fail "当前不是 Ubuntu（$(uname -s)）；本手册的脚本面向 Ubuntu 22.04/24.04。"
fi
printf "架构：%s | 内核：%s | 用户：%s | HOME：%s\n" "$(uname -m)" "$(uname -r)" "$(id -un)" "$HOME"
printf "项目目录：%s\n" "$REPO_DIR"
printf "状态目录：%s（可由 EDGE_WORKBENCH_HOME 覆盖）\n" "$STATE_DIR"

section "CPU / 内存 / 磁盘"
printf "CPU 逻辑核：%s\n" "$(nproc 2>/dev/null || echo unknown)"
if have free; then free -h; else note "未找到 free；无法显示内存。"; fi
if have df; then df -h "$HOME" "$REPO_DIR" 2>/dev/null | awk 'NR==1 || NF>=5'; fi
FREE_GB="$(df -Pk "$HOME" 2>/dev/null | awk 'NR==2 {printf "%.1f", $4/1024/1024}')"
if [ -n "${FREE_GB:-}" ]; then
  if awk -v g="$FREE_GB" 'BEGIN {exit !(g < 60)}'; then
    note "HOME 所在磁盘仅剩 ${FREE_GB}GB；训练+模型缓存建议至少 100GB，安装前请清理或挂载数据盘。"
  else
    pass "磁盘余量 ${FREE_GB}GB（训练/模型缓存建议 >=100GB）"
  fi
fi

section "Python"
PY="$(command -v python3 || true)"
if [ -z "$PY" ]; then
  fail "未找到 python3；先运行 install_prereqs.sh。"
else
  printf "python3：%s（%s）\n" "$PY" "$(python3 --version 2>&1)"
  if python3 -c 'import sys; raise SystemExit(0 if (3,10) <= sys.version_info[:2] < (3,14) else 1)'; then
    pass "Python 版本在 3.10–3.13 范围。"
  else
    fail "Python 需 3.10–3.13；当前 $(python3 --version 2>&1)。"
  fi
  if python3 -c 'import venv' >/dev/null 2>&1; then pass "venv 模块可用。"; else fail "venv 模块不可用；安装 python3-venv。"; fi
  if python3 -m ensurepip --version >/dev/null 2>&1; then
    pass "ensurepip 可用（可以创建带 pip 的 venv）。"
  elif python3 -m virtualenv --version >/dev/null 2>&1; then
    pass "ensurepip 不可用，但 virtualenv 可用（packctl 会兜底）；生产建议仍安装 python3-venv。"
  else
    fail "ensurepip 不可用：Ubuntu 上请 sudo apt-get install python3-venv；否则 packctl 无法创建 venv。"
  fi
  if python3 -c 'import yaml' >/dev/null 2>&1; then pass "PyYAML 已装（系统 Python）。"; else note "系统 Python 无 PyYAML；建议用能力包 venv，不要求全局安装。"; fi
fi

section "GPU / NVIDIA 驱动"
if have nvidia-smi; then
  if nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2>/dev/null; then
    pass "检测到 NVIDIA GPU；训练包可使用 CUDA。"
  else
    fail "nvidia-smi 存在但无法查询 GPU；检查驱动/CUDA 安装。"
  fi
else
  note "未检测到 nvidia-smi：无 NVIDIA GPU 或驱动未装。可用 train-client + 云 GPU，或只做 CPU 小模型验证。"
fi
if have nvcc; then nvcc --version | tail -n 1; else note "未找到 nvcc；PyTorch wheel 自带 CUDA runtime 通常够用，但编译扩展需 CUDA toolkit。"; fi

section "Node.js / npm（TrainBench 前端）"
if have node; then
  NODE_V="$(node --version 2>/dev/null || echo v0)"
  printf "node：%s | npm：%s\n" "$NODE_V" "$(npm --version 2>/dev/null || echo unknown)"
  if node -e 'const v=process.versions.node.split(".").map(Number); process.exit((v[0]>18 || (v[0]===18)) ? 0 : 1)'; then
    pass "Node >=18。"
  else
    fail "Node 版本过低；运行 install_trainbench.sh 自动安装 Node 22。"
  fi
else
  note "未找到 node；运行 install_trainbench.sh 时会安装 Node 22（或加 --skip-node 手工准备）。"
fi

section "容器 / systemd / 端口"
if have docker; then
  docker --version || true
  if docker compose version >/dev/null 2>&1; then pass "docker compose 可用。"; else note "docker compose 不可用；可只用原生 venv 方案。"; fi
  if docker info >/dev/null 2>&1; then pass "当前用户可访问 Docker daemon。"; else note "当前用户不能访问 Docker daemon；需加入 docker 组并重新登录。"; fi
else
  note "未安装 Docker；本手册优先原生 venv，Docker 为可选。"
fi
if have systemctl; then
  if systemctl --user list-units >/dev/null 2>&1; then pass "systemd --user 可用。"; else note "systemd --user 不可用；可直接用 start_*.sh 前台运行。"; fi
else
  note "未找到 systemctl；直接用脚本启动。"
fi
if have ss; then
  for p in 3000 8765; do
    if ss -ltn 2>/dev/null | awk '{print $4}' | grep -qE "[:.]${p}$"; then note "端口 ${p} 已被占用；启动前请改 PORT/ADVISOR_PORT 或停掉旧进程。"; else pass "端口 ${p} 空闲。"; fi
  done
else
  note "未找到 ss；无法检查 3000/8765 端口占用。"
fi

section "网络与上游"
if have curl; then
  if curl -fsSI --max-time 8 https://github.com >/dev/null 2>&1; then pass "可访问 github.com。"; else note "无法访问 github.com；离线/内网环境需准备镜像或离线包。"; fi
  if curl -fsSI --max-time 8 https://huggingface.co >/dev/null 2>&1; then pass "可访问 huggingface.co。"; else note "无法访问 huggingface.co；可切 ModelScope 或配置 HF_ENDPOINT 镜像。"; fi
else
  note "未找到 curl；安装后重试。"
fi

section "结论"
printf "失败：%d | 警告：%d\n" "$FAIL" "$WARN"
if [ "$FAIL" -eq 0 ]; then
  ok "基础检查通过。下一步：bash scripts/install_prereqs.sh；然后按 README 安装能力包与 TrainBench。"
  exit 0
else
  err "有 $FAIL 项必须先修复。"
  exit 1
fi
