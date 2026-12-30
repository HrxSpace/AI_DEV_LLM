#!/usr/bin/env bash
# TrainBench/Vite 兼容补丁：把 debug 加入 optimizeDeps.include。
# 背景：react-markdown -> micromark 会 import CJS 的 debug；某些 npm 全局安装布局下
# Vite 未预打包 debug，浏览器报 "debug/src/browser.js does not provide an export named 'default'"，
# 页面 200 但空白。补丁可重复执行。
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
  if grep -q "optimizeDeps" "$f"; then
    info "已有 optimizeDeps，检查是否需要补 extend：$f"
    python3 - "$f" <<'PY'
import sys
from pathlib import Path
p = Path(sys.argv[1])
s = p.read_text(encoding='utf-8')
if "'extend'" not in s and '"extend"' not in s:
    if "include: ['debug']" in s:
        s = s.replace("include: ['debug']", "include: ['debug', 'extend']", 1)
    elif 'include: ["debug"]' in s:
        s = s.replace('include: ["debug"]', 'include: ["debug", "extend"]', 1)
    else:
        print("已有 optimizeDeps 但未找到 debug include，请手工确认：", p)
        raise SystemExit(0)
    p.write_text(s, encoding='utf-8')
    print("patched extend:", p)
else:
    print("extend already included:", p)
PY
    patched=1
    continue
  fi
  python3 - "$f" <<'PY'
import sys
from pathlib import Path
p = Path(sys.argv[1])
s = p.read_text(encoding='utf-8')
needle = "export default defineConfig({"
if needle not in s:
    raise SystemExit(f"未找到 defineConfig 锚点：{p}")
s = s.replace(needle, needle + "\n  optimizeDeps: { include: ['debug', 'extend'] },", 1)
p.write_text(s, encoding='utf-8')
print("patched:", p)
PY
  patched=1
done
if [ "$patched" -eq 1 ]; then
  ok "TrainBench Vite 补丁已应用（重启 TrainBench 生效）。"
else
  warn "未找到 TrainBench vite.config.ts；如果是源码模式，请确认 TRAINBENCH_SRC。"
fi
