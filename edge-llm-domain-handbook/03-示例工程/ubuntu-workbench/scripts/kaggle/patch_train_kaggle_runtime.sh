#!/usr/bin/env bash
# Kaggle train-kaggle 运行时补丁（可重复执行）：
# 1) 确保 venv 内 torchao>=0.16（PEFT 0.21.2 要求；覆盖 Kaggle 系统预装的 0.10.0）。
# 2) 修复 ms-swift v5 dev 与 twinkle 的 FP16 GradScaler 初始化问题：
#    ms-swift 传 mixed_precision='fp16' 但未传 grad_scaler_config，
#    twinkle 的 set_grad_scaler 直接 self.grad_scaler_config.copy() 会对 None 抛错。
# 3) 修复 twinkle 在 FP16 + accelerate/DDP 下把 LoRA 参数也转成 FP16 的问题：
#    GradScaler 只能反缩放 FP32 梯度；保留 PEFT 默认的 FP32 LoRA 参数即可。
# 4) 修复 twinkle 与 accelerate 的 GradScaler 叠加：
#    twinkle 自己 scale(loss)/unscale_/step/update，但 optimizer 被 accelerate 的
#    AcceleratedOptimizer 包了一层，其内部还有自己的 scaler（从未 scale 过），
#    会在 scaler.step(optimizer) 时报 “Attempted step but _scale is None”。
# 用法：bash scripts/kaggle/patch_train_kaggle_runtime.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

PY="$TRAIN_KAGGLE_VENV/bin/python"
if [ ! -x "$PY" ]; then
  warn "未找到 train-kaggle venv（$TRAIN_KAGGLE_VENV）；无法应用运行时补丁。"
  echo "这通常是 Kaggle 会话重置后 venv 丢失。请先重建环境："
  echo "  bash scripts/kaggle/bootstrap.sh --skip-check --tunnel named --workbench-host workbench.wnf.asia"
  echo "bootstrap 安装完 train-kaggle 后会自动再次运行本补丁脚本。"
  exit 0
fi

section "train-kaggle 运行时补丁"

# 1) torchao：venv 内版本必须 >=0.16，否则 PEFT 0.21.2 在 LoRA 注入时直接报错
ver="$("$PY" - <<'PY' 2>/dev/null || true
try:
    from importlib.metadata import version
    print(version("torchao"))
except Exception:
    print("")
PY
)"
need_torchao=0
if [ -z "$ver" ]; then
  need_torchao=1
elif ! "$PY" - "$ver" <<'PY'
import sys
from packaging.version import Version
sys.exit(0 if Version(sys.argv[1]) >= Version("0.16") else 1)
PY
then
  need_torchao=1
fi
if [ "$need_torchao" -eq 1 ]; then
  info "安装 torchao>=0.16,<0.19（当前：${ver:-未安装}）..."
  "$PY" -m pip install --disable-pip-version-check -U "torchao>=0.16,<0.19"
fi
"$PY" - <<'PY'
import torchao
from peft.import_utils import is_torchao_available
print(f"torchao={torchao.__version__}  is_torchao_available={is_torchao_available()}")
PY

# 2) twinkle：set_grad_scaler 的 None 兜底（上游 dev-swift-v5 当前 bug）
TWINKLE_PY="$(find "$TRAIN_KAGGLE_VENV" -path '*/site-packages/twinkle/model/transformers/transformers.py' -print -quit 2>/dev/null || true)"
if [ -z "$TWINKLE_PY" ] || [ ! -f "$TWINKLE_PY" ]; then
  warn "未找到 twinkle/model/transformers/transformers.py；跳过 twinkle 补丁。"
  exit 0
fi
python3 - "$TWINKLE_PY" <<'PY'
import sys
from pathlib import Path

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
old = "        grad_scaler_config = self.grad_scaler_config.copy()\n"
new = "        grad_scaler_config = (self.grad_scaler_config or {}).copy()\n"
if new in s:
    print("twinkle GradScaler 补丁已存在。")
elif old in s:
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print(f"patched twinkle GradScaler: {p}")
else:
    print("未找到预期代码行；上游可能已修复，跳过。")
PY

# 3) twinkle：FP16 + accelerate/DDP 时保留 FP32 LoRA 参数（PEFT 默认已 upcast），
#    否则 _ensure_lora_dtype 会把 LoRA 参数转回 FP16，GradScaler.unscale_ 报
#    “Attempting to unscale FP16 gradients.”
python3 - "$TWINKLE_PY" <<'PY'
import sys
from pathlib import Path

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
old = "        self._ensure_lora_dtype(self.model)\n"
new = (
    "        # FP16 + accelerate/DDP: keep PEFT's FP32 LoRA params so GradScaler can unscale FP32 grads.\n"
    "        if not (self.mixed_precision == 'fp16' and not self.strategy.owns_update_step()):\n"
    "            self._ensure_lora_dtype(self.model)\n"
)
if new in s:
    print("twinkle FP16 LoRA dtype 补丁已存在。")
elif old in s:
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print(f"patched twinkle FP16 LoRA dtype: {p}")
else:
    print("未找到 _ensure_lora_dtype 调用行；上游可能已修复，跳过。")
PY

# 4) twinkle：FP16 + accelerate 时禁用 AcceleratedOptimizer 内层 scaler，
#    让外层 twinkle GradScaler 独占 scale/unscale/step/update。
python3 - "$TWINKLE_PY" <<'PY'
import sys
from pathlib import Path

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
old = "                scaler.step(optimizer, **kwargs)\n"
new = (
    "                # FP16 + accelerate: disable accelerate's inner scaler; twinkle's scaler owns loss scaling.\n"
    "                if hasattr(optimizer, 'scaler') and optimizer.scaler is not None:\n"
    "                    optimizer.scaler = None\n"
    "                scaler.step(optimizer, **kwargs)\n"
)
if new in s:
    print("twinkle accelerate 内层 scaler 补丁已存在。")
elif old in s:
    s = s.replace(old, new, 1)
    p.write_text(s, encoding="utf-8")
    print(f"patched twinkle accelerate inner scaler: {p}")
else:
    print("未找到 scaler.step(optimizer, **kwargs) 调用行；上游可能已修复，跳过。")
PY
"$PY" -m py_compile "$TWINKLE_PY"
ok "train-kaggle 运行时补丁完成。"
