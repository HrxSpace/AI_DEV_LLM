#!/usr/bin/env bash
# TrainBench/Vite 兼容补丁：把浏览器依赖链中的 CJS 包加入 optimizeDeps.include。
# 背景：react-markdown -> micromark/unified 引入 debug/extend；react-router 引入
# use-sync-external-store；某些 npm 全局安装布局下 Vite 未预打包，页面 200 但空白。
# 补丁可重复执行。
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

patched=0
for f in \
  "$TRAINBENCH_NPM_PREFIX/lib/node_modules/@modelscope/trainbench/vite.config.ts" \
  "$TRAINBENCH_SRC/webui/vite.config.ts"; do
  [ -f "$f" ] || continue
  python3 - "$f" <<'PY'
import re
import sys
from pathlib import Path

p = Path(sys.argv[1])
s = p.read_text(encoding='utf-8')
need = [
    "debug",
    "extend",
    "react-dom/client",
    "use-sync-external-store/shim/with-selector",
    "react-router-dom",
    "react-markdown",
    "@xyflow/react",
]
need_literal = "[" + ", ".join("'" + x + "'" for x in need) + "]"
needle = "export default defineConfig({"

if "optimizeDeps" not in s:
    if needle not in s:
        raise SystemExit(f"未找到 defineConfig 锚点：{p}")
    s = s.replace(needle, needle + "\n  optimizeDeps: { include: " + need_literal + " },", 1)
    p.write_text(s, encoding='utf-8')
    print("patched optimizeDeps:", p)
else:
    new_s, n = re.subn(r"(include\s*:\s*)\[[^\]]*\]", lambda m: m.group(1) + need_literal, s, count=1, flags=re.S)
    if n == 0:
        print("已有 optimizeDeps 但未找到 include 数组，请手工确认：", p)
        raise SystemExit(0)
    if new_s != s:
        p.write_text(new_s, encoding='utf-8')
        print("patched optimizeDeps include:", p)
    else:
        print("optimizeDeps already has required entries:", p)
PY
  patched=1
done
if [ "$patched" -eq 1 ]; then
  ok "TrainBench Vite 补丁已应用（重启 TrainBench 生效）。"
else
  warn "未找到 TrainBench vite.config.ts；如果是源码模式，请确认 TRAINBENCH_SRC。"
fi
