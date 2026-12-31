#!/usr/bin/env bash
# 打包 Kaggle 训练产物与日志，便于在会话结束前下载/上传到 Kaggle Dataset 或 HF Hub。
# 用法：bash scripts/kaggle/export_artifacts.sh [--src DIR] [--dest DIR] [--name NAME]
# 默认打包 $EDGE_HOME/state 下的 trainbench/train、logs、packs；不打包 venvs。
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -d /kaggle/working ]; then
  export EDGE_HOME="${EDGE_HOME:-/kaggle/working/edge-workbench}"
fi
# shellcheck source=../common.sh
. "$SCRIPT_DIR/../common.sh"

SRC=""
DEST="$EDGE_HOME/exports"
NAME=""
while [ $# -gt 0 ]; do
  case "$1" in
    --src) SRC="${2:-}"; shift 2 ;;
    --dest) DEST="${2:-}"; shift 2 ;;
    --name) NAME="${2:-}"; shift 2 ;;
    -h|--help) echo "用法：bash scripts/kaggle/export_artifacts.sh [--src DIR] [--dest DIR] [--name NAME]"; exit 0 ;;
    *) err "未知参数：$1"; exit 2 ;;
  esac
done

mkdir -p "$DEST"
ts="$(date +%Y%m%d-%H%M%S)"
name="${NAME:-edge-workbench-artifacts-$ts}"
archive="$DEST/$name.tar.gz"

if [ -n "$SRC" ]; then
  if [ ! -d "$SRC" ]; then
    err "源目录不存在：$SRC"
    exit 1
  fi
  tar -czf "$archive" -C "$(dirname "$SRC")" "$(basename "$SRC")"
  echo "打包目录：$SRC"
else
  rels=()
  for rel in trainbench/train logs packs; do
    if [ -e "$STATE_DIR/$rel" ]; then rels+=("$rel"); fi
  done
  if [ "${#rels[@]}" -eq 0 ]; then
    err "没有可打包内容（$STATE_DIR 下未找到 trainbench/train、logs、packs）；可用 --src 指定目录。"
    exit 1
  fi
  tar -czf "$archive" -C "$STATE_DIR" "${rels[@]}"
  echo "打包内容：${rels[*]}（来自 $STATE_DIR；不含 venvs）"
fi

size="$(du -h "$archive" | awk '{print $1}')"
hash="$(sha256sum "$archive" | awk '{print $1}')"
ok "已打包：$archive（$size）"
echo "sha256: $hash"
echo "下一步：下载该文件，或上传到 Kaggle Dataset / Hugging Face Hub；Kaggle 会话结束会丢失 /kaggle/working，请及时导出。"
