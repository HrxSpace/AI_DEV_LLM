#!/usr/bin/env bash
# 公共环境与输出函数；被其他脚本 source。
# shellcheck shell=bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EDGE_HOME="${EDGE_HOME:-$HOME/edge-workbench}"
export EDGE_HOME
export EDGE_WORKBENCH_HOME="${EDGE_WORKBENCH_HOME:-$EDGE_HOME/state}"
STATE_DIR="$EDGE_WORKBENCH_HOME"
VENV_ROOT="$STATE_DIR/venvs"
CORE_VENV="$VENV_ROOT/core"
TRAIN_VENV="$VENV_ROOT/train-cuda"
TRAIN_KAGGLE_VENV="$VENV_ROOT/train-kaggle"
TRAIN_CLIENT_VENV="$VENV_ROOT/train-client"
TRAINBENCH_HOME="${TRAINBENCH_HOME:-$STATE_DIR/trainbench}"
TRAINBENCH_SRC="${TRAINBENCH_SRC:-$EDGE_HOME/upstream/trainbench}"
TRAINBENCH_NPM_PREFIX="${TRAINBENCH_NPM_PREFIX:-$EDGE_HOME/npm}"
# 固定到已验证版本，避免上游 dev/main 分支变动导致环境漂移；可用同名环境变量覆盖。
TRAINBENCH_NPM_SPEC="${TRAINBENCH_NPM_SPEC:-@modelscope/trainbench@0.0.1-dev1}"
CLOUDFLARED_VERSION="${CLOUDFLARED_VERSION:-2026.12.2}"
export STATE_DIR VENV_ROOT CORE_VENV TRAIN_VENV TRAIN_KAGGLE_VENV TRAIN_CLIENT_VENV TRAINBENCH_HOME TRAINBENCH_SRC TRAINBENCH_NPM_PREFIX
export TRAINBENCH_NPM_SPEC CLOUDFLARED_VERSION

if [ -t 1 ]; then
  C_RESET='\033[0m'; C_INFO='\033[36m'; C_OK='\033[32m'; C_WARN='\033[33m'; C_ERR='\033[31m'; C_BOLD='\033[1m'
else
  C_RESET=''; C_INFO=''; C_OK=''; C_WARN=''; C_ERR=''; C_BOLD=''
fi

info() { printf "${C_INFO}[INFO]${C_RESET} %s\n" "$*"; }
ok()   { printf "${C_OK}[ OK ]${C_RESET} %s\n" "$*"; }
warn() { printf "${C_WARN}[WARN]${C_RESET} %s\n" "$*"; }
err()  { printf "${C_ERR}[FAIL]${C_RESET} %s\n" "$*" >&2; }
section() { printf "\n${C_BOLD}== %s ==${C_RESET}\n" "$*"; }

have() { command -v "$1" >/dev/null 2>&1; }

if [ "${EUID:-$(id -u)}" -eq 0 ]; then SUDO=""; else SUDO="sudo"; fi

mkdir -p "$STATE_DIR" "$TRAINBENCH_HOME" 2>/dev/null || true

is_ubuntu() {
  if [ -r /etc/os-release ]; then
    # shellcheck disable=SC1091
    . /etc/os-release
    [ "${ID:-}" = "ubuntu" ] || printf '%s' "${PRETTY_NAME:-}" | grep -qi ubuntu
  else
    return 1
  fi
}
