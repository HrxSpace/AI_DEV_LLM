#!/usr/bin/env bash
# Kaggle 2×T4 环境体检（只读；不安装、不修改系统）。
# 用法：bash scripts/kaggle/check_kaggle.sh
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

FAIL=0
WARN=0
pass() { ok "$*"; }
fail() { err "$*"; FAIL=$((FAIL + 1)); }
note() { warn "$*"; WARN=$((WARN + 1)); }

section "Kaggle / Ubuntu"
if is_ubuntu; then
  pass "Ubuntu：$(. /etc/os-release && printf '%s' "${PRETTY_NAME:-unknown}")"
else
  fail "当前不是 Ubuntu（$(uname -s)）；Kaggle 镜像应满足。"
fi
printf "架构：%s | 内核：%s | 用户：%s | HOME：%s\n" "$(uname -m)" "$(uname -r)" "$(id -un)" "$HOME"
printf "项目目录：%s\n" "$REPO_DIR"
printf "EDGE_HOME：%s\n" "$EDGE_HOME"

section "GPU / CUDA（期望 2×T4 16GB）"
if ! have nvidia-smi; then
  fail "未找到 nvidia-smi；请确认 Kaggle 已启用 GPU（Settings → Accelerator → GPU T4 x2）。"
else
  nvidia-smi --query-gpu=index,name,memory.total,driver_version,compute_cap --format=csv,noheader 2>/dev/null || true
  GPU_COUNT="$(nvidia-smi -L 2>/dev/null | grep -c '^GPU ' || true)"
  printf "GPU 数量：%s\n" "${GPU_COUNT:-0}"
  if [ "${GPU_COUNT:-0}" -ge 2 ]; then
    pass "检测到 ${GPU_COUNT} 张 GPU（Kaggle T4 x2 正常）。"
  elif [ "${GPU_COUNT:-0}" -eq 1 ]; then
    note "只检测到 1 张 GPU；Kaggle 需在 Settings 里选择 GPU T4 x2。"
  else
    fail "未检测到 GPU；Advisor 可运行，但训练/导出验证不可进行。"
  fi
fi
if have nvcc; then nvcc --version | tail -n 1; else note "未找到 nvcc；PyTorch wheel 自带 CUDA runtime 通常够用，但编译扩展可能需要 CUDA toolkit。"; fi

section "PyTorch / BF16 能力"
if ! have python3; then
  fail "未找到 python3。"
else
  if python3 -c 'import sys; raise SystemExit(0 if (3,10) <= sys.version_info[:2] < (3,14) else 1)' >/dev/null 2>&1; then
    pass "Python 在 3.10–3.13 范围（Kaggle 2026-12 为 3.13）。"
  else
    fail "Python 需 3.10–3.13；当前 $(python3 --version 2>&1)。"
  fi
  if python3 -c 'import ensurepip' >/dev/null 2>&1 || python3 -m virtualenv --version >/dev/null 2>&1; then
    pass "venv 创建工具可用（ensurepip 或 virtualenv）。"
  else
    note "ensurepip 不可用且没有 virtualenv；bootstrap 会尝试安装用户级 virtualenv，失败则需先装 python3-venv。"
  fi
  python3 - <<'PY' || true
import sys
print("python:", sys.version.split()[0])
try:
    import torch
    print("torch:", torch.__version__)
    print("cuda_available:", torch.cuda.is_available())
    print("device_count:", torch.cuda.device_count())
    if torch.cuda.is_available():
        print("device0:", torch.cuda.get_device_name(0))
        print("capability0:", torch.cuda.get_device_capability(0))
        print("bf16_supported:", torch.cuda.is_bf16_supported())
        try:
            print("bf16_supported(including_emulation=False):",
                  torch.cuda.is_bf16_supported(including_emulation=False))
        except TypeError:
            print("bf16_supported(including_emulation=False): n/a")
except Exception as exc:
    print("torch check failed:", type(exc).__name__, exc)
PY
  if python3 -c "import torch; assert torch.cuda.is_available()" >/dev/null 2>&1; then
    pass "PyTorch CUDA 可用。"
  else
    note "PyTorch CUDA 不可用或未安装；train-kaggle 需要 Kaggle 预装 CUDA torch。"
  fi
  CAP="$(python3 -c 'import torch; print(torch.cuda.get_device_capability(0)[0] if torch.cuda.is_available() else -1)' 2>/dev/null || echo -1)"
  if [ "${CAP:--1}" -ge 8 ]; then
    pass "Ampere+：可使用 BF16；仍需按模型/框架验证 FlashAttention-2 支持。"
  elif [ "${CAP:--1}" -eq 7 ]; then
    note "Turing/T4：torch.cuda.is_bf16_supported() 可能因 PyTorch 模拟返回 True，但不是原生 BF16；请用 FP16 + SDPA/eager，不要用 flash_attention_2。"
  else
    note "未检测到支持的 GPU，或架构低于 Turing；训练用 FP16/CPU 需另行验证。"
  fi
fi

section "内存 / 磁盘 / Kaggle 目录"
if have free; then free -h; fi
if have df; then df -h /kaggle/working /kaggle/temp "$HOME" 2>/dev/null | awk 'NR==1 || NF>=5' || true; fi
for d in /kaggle/input /kaggle/working /kaggle/temp; do
  if [ -d "$d" ]; then pass "存在目录：$d"; else note "未找到目录：$d"; fi
done
if [ -d /kaggle/input ]; then
  printf "Kaggle Dataset 挂载（前 10 项）：\n"
  ls -1 /kaggle/input 2>/dev/null | head -n 10 || true
fi

section "工具 / 网络"
for c in git curl node npm cloudflared; do
  if have "$c"; then printf "%-12s %s\n" "$c" "$(command -v "$c")"; else note "未找到 $c（Kaggle bootstrap 会按需安装 node/cloudflared）。"; fi
done
if have curl; then
  for url in https://github.com https://huggingface.co https://www.cloudflare.com; do
    if curl -fsSI --max-time 8 "$url" >/dev/null 2>&1; then pass "可访问 $url"; else note "无法访问 $url（可能是 Kaggle 网络/代理限制）。"; fi
  done
fi
if [ -w /kaggle/working ]; then pass "/kaggle/working 可写。"; else note "/kaggle/working 不可写或不存在。"; fi

section "结论"
printf "失败：%d | 警告：%d\n" "$FAIL" "$WARN"
if [ "$FAIL" -eq 0 ]; then
  ok "Kaggle 基础检查通过。下一步：bash scripts/kaggle/bootstrap.sh --tunnel none"
  echo "注意：T4 训练必须使用 FP16 + SDPA/eager；2×T4 无 NVLink，9B 需双卡 DeepSpeed/FSDP。"
  exit 0
else
  err "有 $FAIL 项必须先修复。"
  exit 1
fi
