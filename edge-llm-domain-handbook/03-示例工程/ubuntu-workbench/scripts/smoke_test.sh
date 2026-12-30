#!/usr/bin/env bash
# 启动后冒烟测试：Advisor 健康检查 + 推荐接口 + packctl 计划 + 可选 TrainBench 检查。
# 用法：bash scripts/smoke_test.sh
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=common.sh
. "$SCRIPT_DIR/common.sh"

PASS=0
FAIL=0
okn() { PASS=$((PASS + 1)); ok "$*"; }
bad() { FAIL=$((FAIL + 1)); err "$*"; }

if [ ! -x "$CORE_VENV/bin/python" ]; then
  err "未找到 $CORE_VENV；请先安装 core,advisor 能力包。"
  exit 1
fi

section "1. 静态/单元测试"
cd "$REPO_DIR"
if "$CORE_VENV/bin/python" -m compileall -q advisor packs; then okn "Python 语法编译通过。"; else bad "Python 语法编译失败。"; fi
if "$CORE_VENV/bin/python" -m unittest discover -s advisor/tests >/tmp/edge-workbench-unittest.log 2>&1; then
  okn "Advisor 单元测试通过（日志：/tmp/edge-workbench-unittest.log）。"
else
  bad "Advisor 单元测试失败；查看 /tmp/edge-workbench-unittest.log。"
  tail -n 30 /tmp/edge-workbench-unittest.log || true
fi

section "2. packctl 预检"
if "$CORE_VENV/bin/python" packs/packctl.py plan --packs core,advisor,export-gguf --json >/tmp/edge-workbench-packplan.json 2>/tmp/edge-workbench-packplan.err; then
  okn "packctl plan 可运行（/tmp/edge-workbench-packplan.json）。"
else
  bad "packctl plan 失败；查看 /tmp/edge-workbench-packplan.err。"
  cat /tmp/edge-workbench-packplan.err || true
fi

section "3. Advisor 健康与推荐接口"
ADVISOR_PORT="${ADVISOR_PORT:-8765}"
ADVISOR_URL="http://127.0.0.1:${ADVISOR_PORT}"
STARTED_PID=""
cleanup() { if [ -n "$STARTED_PID" ] && kill -0 "$STARTED_PID" 2>/dev/null; then kill "$STARTED_PID" 2>/dev/null || true; wait "$STARTED_PID" 2>/dev/null || true; fi; }
trap cleanup EXIT
if curl -fsS --max-time 3 "$ADVISOR_URL/health" >/dev/null 2>&1; then
  okn "Advisor 已在运行：$ADVISOR_URL"
else
  info "Advisor 未运行，临时启动（端口 ${ADVISOR_PORT}）..."
  ( cd "$REPO_DIR" && ADVISOR_HOST=127.0.0.1 ADVISOR_PORT="$ADVISOR_PORT" "$CORE_VENV/bin/python" advisor/app.py >/tmp/edge-workbench-advisor-smoke.log 2>&1 ) &
  STARTED_PID=$!
  for _ in $(seq 1 20); do
    if curl -fsS --max-time 2 "$ADVISOR_URL/health" >/dev/null 2>&1; then break; fi
    sleep 0.5
  done
fi
if curl -fsS --max-time 5 "$ADVISOR_URL/health" >/tmp/edge-workbench-health.json 2>/dev/null; then
  okn "Advisor /health：$(tr -d '\n' </tmp/edge-workbench-health.json | cut -c1-200)"
else
  bad "Advisor /health 失败；查看 /tmp/edge-workbench-advisor-smoke.log。"
fi
if curl -fsS --max-time 15 -X POST "$ADVISOR_URL/api/recommend" -H 'Content-Type: application/json' \
  --data-binary "@$REPO_DIR/examples/requirement_compressor.json" >/tmp/edge-workbench-recommend.json 2>/dev/null; then
  if "$CORE_VENV/bin/python" -c 'import json,sys; d=json.load(open("/tmp/edge-workbench-recommend.json",encoding="utf-8")); assert d["ok"] and d["recommended"]; print(d["recommended"][0]["name"], d["recommended"][0]["suggested"]["quant"])' >/tmp/edge-workbench-top.txt 2>/dev/null; then
    okn "Advisor /api/recommend 成功；Top1：$(cat /tmp/edge-workbench-top.txt)"
  else
    bad "推荐接口返回格式异常。"
  fi
else
  bad "Advisor /api/recommend 请求失败。"
fi

section "4. TrainBench（可选）"
TB_URL="${TRAINBENCH_URL:-http://127.0.0.1:3000}"
if curl -fsS --max-time 3 "$TB_URL" >/dev/null 2>&1; then
  okn "TrainBench 可访问：$TB_URL"
else
  warn "TrainBench 未运行或端口不是 3000；这不影响 Advisor 冒烟测试。启动后可用 TRAINBENCH_URL=... 重跑。"
fi

section "结论"
printf "通过：%d | 失败：%d\n" "$PASS" "$FAIL"
if [ "$FAIL" -eq 0 ]; then ok "冒烟测试通过。"; exit 0; else err "冒烟测试有失败项。"; exit 1; fi
