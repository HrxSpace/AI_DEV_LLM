#!/usr/bin/env bash
# TrainBench/Vite 兼容补丁。
# 1) 只预打包明确列出的外部依赖，避免把 @/ 内部源码模块也打包（会导致 LocaleProvider 等 Context 出现两份）。
# 2) 显式预打包 react-markdown / react-router / xyflow 链中的 CJS 依赖，避免页面 200 但空白。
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
    "react",
    "react-dom",
    "react-dom/client",
    "react/jsx-runtime",
    "react/jsx-dev-runtime",
    "react-router-dom",
    "react-markdown",
    "@xyflow/react",
    "@lobehub/icons-static-svg",
    "class-variance-authority",
    "clsx",
    "gpt-tokenizer",
    "lucide-react",
    "next-themes",
    "radix-ui",
    "sonner",
    "tailwind-merge",
    "yaml",
    "debug",
    "extend",
    "use-sync-external-store/shim/with-selector",
]
need_literal = "[\n" + "".join("      '" + x + "',\n" for x in need) + "    ]"
block = "optimizeDeps: {\n    noDiscovery: true,\n    include: " + need_literal + ",\n  }"
needle = "export default defineConfig({"

if "optimizeDeps" not in s:
    if needle not in s:
        raise SystemExit(f"未找到 defineConfig 锚点：{p}")
    s = s.replace(needle, needle + "\n  " + block + ",", 1)
    p.write_text(s, encoding='utf-8')
    print("patched optimizeDeps (noDiscovery):", p)
else:
    # 替换整个 optimizeDeps 对象（该对象只包含 include/noDiscovery）
    new_s, n = re.subn(r"optimizeDeps\s*:\s*\{[^{}]*\}", block, s, count=1, flags=re.S)
    if n == 0:
        print("已有 optimizeDeps 但无法安全替换，请手工确认：", p)
        raise SystemExit(0)
    if new_s != s:
        p.write_text(new_s, encoding='utf-8')
        print("patched optimizeDeps (noDiscovery):", p)
    else:
        print("optimizeDeps already configured:", p)
PY
  patched=1
done
if [ "$patched" -eq 1 ]; then
  ok "TrainBench Vite 补丁已应用（重启 TrainBench 生效）。"
else
  warn "未找到 TrainBench vite.config.ts；如果是源码模式，请确认 TRAINBENCH_SRC。"
fi
