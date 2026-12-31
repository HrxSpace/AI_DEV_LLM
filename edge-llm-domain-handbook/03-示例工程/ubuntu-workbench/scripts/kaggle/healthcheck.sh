#!/usr/bin/env bash
# Kaggle 工作台健康检查：服务、隧道、Access、torchao、twinkle 补丁、最新 adapter。
# 用法：bash scripts/kaggle/healthcheck.sh [--skip-tunnel] [--strict] [--require-adapter] [--host HOST]
# 退出码：0 = 无 FAIL；1 = 有 FAIL。
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

SKIP_TUNNEL=0
STRICT=0
REQUIRE_ADAPTER=0
HOST="${WORKBENCH_HOST:-}"
while [ $# -gt 0 ]; do
  case "$1" in
    --skip-tunnel) SKIP_TUNNEL=1; shift ;;
    --strict) STRICT=1; shift ;;
    --require-adapter) REQUIRE_ADAPTER=1; shift ;;
    --host) HOST="${2:-}"; shift 2 ;;
    -h|--help) echo "用法：bash scripts/kaggle/healthcheck.sh [--skip-tunnel] [--strict] [--require-adapter] [--host HOST]"; exit 0 ;;
    *) err "未知参数：$1"; exit 2 ;;
  esac
done

PASS=0; WARN=0; FAIL=0
hc_pass() { PASS=$((PASS + 1)); ok "$*"; }
hc_warn() { WARN=$((WARN + 1)); warn "$*"; }
hc_fail() { FAIL=$((FAIL + 1)); err "$*"; }

section "工作台健康检查"

# 1) venv + torchao
PY="$TRAIN_KAGGLE_VENV/bin/python"
if [ ! -x "$PY" ]; then
  hc_fail "train-kaggle venv 不存在：$PY（先运行 bootstrap）"
else
  hc_pass "train-kaggle venv：$PY"
  if "$PY" -c 'from importlib.metadata import version; from packaging.version import Version; import sys; sys.exit(0 if Version(version("torchao")) >= Version("0.16") else 1)' 2>/dev/null; then
    hc_pass "torchao >= 0.16：$("$PY" -c 'from importlib.metadata import version; print(version("torchao"))' 2>/dev/null)"
  else
    hc_fail "torchao 缺失或 < 0.16（PEFT 0.21.2 要求）"
  fi
  if "$PY" -c 'from peft.import_utils import is_torchao_available; assert is_torchao_available()' 2>/dev/null; then
    hc_pass "peft.is_torchao_available() = True"
  else
    hc_fail "peft.is_torchao_available() 未通过"
  fi
fi

# 2) twinkle 运行时补丁
TWINKLE_PY="$(find "$TRAIN_KAGGLE_VENV" -path '*/site-packages/twinkle/model/transformers/transformers.py' -print -quit 2>/dev/null || true)"
if [ -z "$TWINKLE_PY" ] || [ ! -f "$TWINKLE_PY" ]; then
  hc_fail "未找到 twinkle/model/transformers/transformers.py"
else
  if grep -qF 'grad_scaler_config = (self.grad_scaler_config or {}).copy()' "$TWINKLE_PY"; then
    hc_pass "twinkle GradScaler None 补丁"
  else
    hc_fail "twinkle GradScaler None 补丁缺失"
  fi
  if grep -qF "if not (self.mixed_precision == 'fp16' and not self.strategy.owns_update_step()):" "$TWINKLE_PY"; then
    hc_pass "twinkle FP16 LoRA dtype 补丁"
  else
    hc_fail "twinkle FP16 LoRA dtype 补丁缺失"
  fi
  if grep -qF 'optimizer.scaler = None' "$TWINKLE_PY"; then
    hc_pass "twinkle accelerate 内层 scaler 补丁"
  else
    hc_fail "twinkle accelerate 内层 scaler 补丁缺失"
  fi
fi

# 3) Advisor / TrainBench
ADV_URL="http://127.0.0.1:${ADVISOR_PORT:-8765}/health"
adv_body="$(curl -fsS -m 5 "$ADV_URL" 2>/dev/null || true)"
if printf '%s' "$adv_body" | grep -qE '"status"[[:space:]]*:[[:space:]]*"ok"'; then
  hc_pass "Advisor 健康：$ADV_URL"
else
  hc_fail "Advisor 不可用或未返回 status=ok：$ADV_URL"
fi
TB_URL="http://127.0.0.1:${PORT:-3000}/"
tb_code="$(curl -sS -m 5 -o /dev/null -w '%{http_code}' "$TB_URL" 2>/dev/null || true)"
if [ "$tb_code" = "200" ]; then
  hc_pass "TrainBench HTTP 200：$TB_URL"
else
  hc_fail "TrainBench 不可用（HTTP ${tb_code:-无响应}）：$TB_URL"
fi

# 4) 隧道 + Access
if [ "$SKIP_TUNNEL" -eq 1 ]; then
  info "跳过隧道/Access 检查（--skip-tunnel）"
else
  CF_PID="$STATE_DIR/pids/cloudflared.pid"
  CF_LOG="$STATE_DIR/logs/cloudflared-named.log"
  if [ -f "$CF_PID" ] && kill -0 "$(cat "$CF_PID" 2>/dev/null)" 2>/dev/null; then
    hc_pass "cloudflared 进程存活（PID $(cat "$CF_PID")）"
  else
    if [ "$STRICT" -eq 1 ]; then hc_fail "cloudflared 未运行"; else hc_warn "cloudflared 未运行"; fi
  fi
  if [ -f "$CF_LOG" ] && grep -q "Registered tunnel connection" "$CF_LOG" 2>/dev/null; then
    hc_pass "Named Tunnel 已注册连接"
  else
    if [ "$STRICT" -eq 1 ]; then hc_fail "Named Tunnel 日志未见 Registered tunnel connection"; else hc_warn "Named Tunnel 未见注册连接"; fi
  fi
  if [ -n "$HOST" ]; then
    if acc_out="$(bash "$SCRIPT_DIR/check_access.sh" "$HOST" 2>&1)"; then
      hc_pass "Access 检查通过：$HOST"
    else
      if [ "$STRICT" -eq 1 ]; then hc_fail "Access 检查未通过：$HOST（公网可访问）"; else hc_warn "Access 未通过：$HOST 公网可访问"; fi
      printf '%s\n' "$acc_out" | tail -n 2 | sed 's/^/    /'
    fi
  else
    hc_warn "未提供 WORKBENCH_HOST/--host，跳过 Access 检查"
  fi
fi

# 5) 最新 adapter
ADAPTER_CONFIG="$(find "$STATE_DIR/trainbench/train" -name adapter_config.json -printf '%T@ %p\n' 2>/dev/null | sort -n | tail -1 | cut -d' ' -f2- || true)"
if [ -n "$ADAPTER_CONFIG" ] && [ -f "$ADAPTER_CONFIG" ]; then
  hc_pass "最新 adapter：$(dirname "$ADAPTER_CONFIG")"
else
  if [ "$REQUIRE_ADAPTER" -eq 1 ]; then hc_fail "未找到 adapter_config.json"; else hc_warn "尚未找到 adapter_config.json（训练前正常）"; fi
fi

section "汇总"
echo "PASS=$PASS  WARN=$WARN  FAIL=$FAIL"
if [ "$FAIL" -gt 0 ]; then
  err "健康检查有 $FAIL 项失败"
  exit 1
fi
ok "健康检查通过"
