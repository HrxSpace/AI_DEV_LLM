#!/usr/bin/env bash
# 一键 A/B 验证：自动定位 adapter，跑基座/LoRA 的 transformers infer，并生成身份+领域报告。
# 用法：bash scripts/kaggle/verify_adapter.sh [--adapter DIR] [--identity-gold FILE]
#       [--domain-gold FILE] [--base-model ID] [--out-dir DIR] [--max-new-tokens N]
#       [--skip-base] [--strict] [--dry-run]
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

ADAPTER=""
IDENTITY_GOLD="$REPO_DIR/data/identity_eval.jsonl"
DOMAIN_GOLD=""
BASE_MODEL="hf://Qwen/Qwen3.5-2B-Base"
OUT_DIR=""
MAX_NEW=256
SKIP_BASE=0
STRICT=0
DRY_RUN=0
while [ $# -gt 0 ]; do
  case "$1" in
    --adapter) ADAPTER="${2:-}"; shift 2 ;;
    --identity-gold) IDENTITY_GOLD="${2:-}"; shift 2 ;;
    --domain-gold) DOMAIN_GOLD="${2:-}"; shift 2 ;;
    --base-model) BASE_MODEL="${2:-}"; shift 2 ;;
    --out-dir) OUT_DIR="${2:-}"; shift 2 ;;
    --max-new-tokens) MAX_NEW="${2:-256}"; shift 2 ;;
    --skip-base) SKIP_BASE=1; shift ;;
    --strict) STRICT=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) echo "用法：bash scripts/kaggle/verify_adapter.sh [--adapter DIR] [--identity-gold FILE] [--domain-gold FILE] [--base-model ID] [--out-dir DIR] [--max-new-tokens N] [--skip-base] [--strict] [--dry-run]"; exit 0 ;;
    *) err "未知参数：$1"; exit 2 ;;
  esac
done

if [ -z "$DOMAIN_GOLD" ]; then
  if [ -f "$STATE_DIR/datasets/domain/domain_gold.jsonl" ]; then
    DOMAIN_GOLD="$STATE_DIR/datasets/domain/domain_gold.jsonl"
  else
    DOMAIN_GOLD="$REPO_DIR/../samples/gold_domain.jsonl"
  fi
fi

PY="$TRAIN_KAGGLE_VENV/bin/python"
if [ "$DRY_RUN" -eq 0 ] && [ ! -x "$PY" ]; then
  err "未找到 train-kaggle venv（$PY）；请先运行 bootstrap。"
  exit 1
fi
if [ -z "$OUT_DIR" ]; then
  OUT_DIR="$STATE_DIR/verify/$(date +%Y%m%d-%H%M%S)"
fi
mkdir -p "$OUT_DIR"

# 定位 adapter：--adapter 可以给任务输出目录、v0-* 目录或 checkpoint 目录
if [ -n "$ADAPTER" ]; then
  if [ ! -f "$ADAPTER/adapter_config.json" ]; then
    found="$(find "$ADAPTER" -name adapter_config.json -printf '%T@ %p\n' 2>/dev/null | sort -n | tail -1 | cut -d' ' -f2- || true)"
    if [ -z "$found" ]; then
      err "在 $ADAPTER 下未找到 adapter_config.json"
      exit 1
    fi
    ADAPTER="$(dirname "$found")"
  fi
else
  found="$(find "$STATE_DIR/trainbench/train" -name adapter_config.json -printf '%T@ %p\n' 2>/dev/null | sort -n | tail -1 | cut -d' ' -f2- || true)"
  if [ -z "$found" ]; then
    err "未找到 adapter_config.json；请先训练，或用 --adapter 指定目录。"
    exit 1
  fi
  ADAPTER="$(dirname "$found")"
fi
[ -f "$ADAPTER/adapter_config.json" ] || { err "adapter 目录缺少 adapter_config.json：$ADAPTER"; exit 1; }
echo "ADAPTER=$ADAPTER"

run_infer() { # name prompts output with_adapter
  local name="$1" prompts="$2" output="$3" with_adapter="$4"
  local cmd=("$PY" -m swift.dev.cli.infer --model "$BASE_MODEL" \
    --torch_dtype float16 --attn_impl sdpa --sampler transformers --enable_thinking false \
    --dataset "$prompts" --max_new_tokens "$MAX_NEW" --temperature 0 --result_path "$output")
  if [ "$with_adapter" -eq 1 ]; then cmd+=(--adapters "$ADAPTER"); fi
  if [ "$DRY_RUN" -eq 1 ]; then
    printf '%q ' "${cmd[@]}"; echo
    return 0
  fi
  echo "+ ${cmd[*]}"
  if ! CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES:-0}" "${cmd[@]}" > "$OUT_DIR/${name}.log" 2>&1; then
    err "$name 推理失败；日志：$OUT_DIR/${name}.log"
    tail -n 30 "$OUT_DIR/${name}.log" || true
    exit 1
  fi
  if [ ! -s "$output" ]; then
    err "$name 没有产生输出：$output；日志：$OUT_DIR/${name}.log"
    exit 1
  fi
  ok "$name 完成：$output（$(wc -l < "$output") 行）"
}

if [ "$DRY_RUN" -eq 0 ]; then
  "$PY" "$SCRIPT_DIR/eval_identity.py" --gold "$IDENTITY_GOLD" --emit-prompts "$OUT_DIR/identity_prompts.jsonl"
  if [ -f "$DOMAIN_GOLD" ]; then
    "$PY" "$SCRIPT_DIR/eval_domain.py" --gold "$DOMAIN_GOLD" --emit-prompts "$OUT_DIR/domain_prompts.jsonl"
  else
    warn "未找到领域 gold（$DOMAIN_GOLD），跳过领域评测。"
  fi
fi

if [ "$SKIP_BASE" -eq 0 ]; then
  run_infer identity_base "$OUT_DIR/identity_prompts.jsonl" "$OUT_DIR/identity_base.jsonl" 0
fi
run_infer identity_lora "$OUT_DIR/identity_prompts.jsonl" "$OUT_DIR/identity_lora.jsonl" 1
if [ -f "$DOMAIN_GOLD" ]; then
  if [ "$SKIP_BASE" -eq 0 ]; then
    run_infer domain_base "$OUT_DIR/domain_prompts.jsonl" "$OUT_DIR/domain_base.jsonl" 0
  fi
  run_infer domain_lora "$OUT_DIR/domain_prompts.jsonl" "$OUT_DIR/domain_lora.jsonl" 1
fi

if [ "$DRY_RUN" -eq 1 ]; then
  echo "dry-run 完成；未执行推理。"
  exit 0
fi

ID_ARGS=(--gold "$IDENTITY_GOLD" --lora "$OUT_DIR/identity_lora.jsonl" \
  --out-md "$OUT_DIR/identity_report.md" --out-json "$OUT_DIR/identity_report.json")
if [ "$SKIP_BASE" -eq 0 ]; then ID_ARGS+=(--base "$OUT_DIR/identity_base.jsonl"); fi
if [ "$STRICT" -eq 1 ]; then ID_ARGS+=(--strict); fi
"$PY" "$SCRIPT_DIR/eval_identity.py" --score "${ID_ARGS[@]}"

if [ -f "$DOMAIN_GOLD" ]; then
  DOM_ARGS=(--gold "$DOMAIN_GOLD" --lora "$OUT_DIR/domain_lora.jsonl" \
    --out-md "$OUT_DIR/domain_report.md" --out-json "$OUT_DIR/domain_report.json")
  if [ "$SKIP_BASE" -eq 0 ]; then DOM_ARGS+=(--base "$OUT_DIR/domain_base.jsonl"); fi
  if [ "$STRICT" -eq 1 ]; then DOM_ARGS+=(--strict); fi
  "$PY" "$SCRIPT_DIR/eval_domain.py" "${DOM_ARGS[@]}"
fi

ok "验证完成：$OUT_DIR"
echo "身份报告：$OUT_DIR/identity_report.md"
if [ -f "$DOMAIN_GOLD" ]; then echo "领域报告：$OUT_DIR/domain_report.md"; fi
