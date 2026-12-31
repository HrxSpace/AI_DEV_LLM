#!/usr/bin/env bash
# 打包 Kaggle 训练产物与日志，便于在会话结束前下载/上传到 Kaggle Dataset 或 HF Hub。
# 用法：bash scripts/kaggle/export_artifacts.sh [--src DIR] [--dest DIR] [--name NAME] [--no-provenance]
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
PROVENANCE=1
while [ $# -gt 0 ]; do
  case "$1" in
    --src) SRC="${2:-}"; shift 2 ;;
    --dest) DEST="${2:-}"; shift 2 ;;
    --name) NAME="${2:-}"; shift 2 ;;
    --no-provenance) PROVENANCE=0; shift ;;
    -h|--help) echo "用法：bash scripts/kaggle/export_artifacts.sh [--src DIR] [--dest DIR] [--name NAME]"; exit 0 ;;
    *) err "未知参数：$1"; exit 2 ;;
  esac
done

mkdir -p "$DEST"
ts="$(date +%Y%m%d-%H%M%S)"
name="${NAME:-edge-workbench-artifacts-$ts}"
archive="$DEST/$name.tar.gz"
prov="$DEST/$name-provenance.json"
PROV_OK=0

if [ "$PROVENANCE" -eq 1 ]; then
  if [ -x "$TRAIN_KAGGLE_VENV/bin/python" ]; then
    PROV_PY="$TRAIN_KAGGLE_VENV/bin/python"
  else
    PROV_PY="python3"
  fi
  if "$PROV_PY" "$SCRIPT_DIR/build_provenance.py" \
      --out "$prov" --state "$STATE_DIR" --repo "$REPO_DIR" \
      --manifest "$REPO_DIR/packs/manifests/train-kaggle.yaml"; then
    if [ -z "$SRC" ]; then
      cp "$prov" "$STATE_DIR/provenance.json"
      PROV_OK=1
    fi
  else
    warn "provenance 生成失败；继续打包（不包含 provenance.json）。"
  fi
fi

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
  if [ "$PROV_OK" -eq 1 ]; then rels+=("provenance.json"); fi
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
if [ "$PROVENANCE" -eq 1 ] && [ -f "$prov" ]; then
  echo "provenance: $prov"
fi
echo "下一步：下载该文件，或上传到 Kaggle Dataset / Hugging Face Hub；Kaggle 会话结束会丢失 /kaggle/working，请及时导出。"
