<#
.SYNOPSIS
  启动 llama.cpp 的 llama-server，提供 OpenAI 兼容 API（Windows PowerShell）。

.DESCRIPTION
  示例（Qwen3.5-4B + 视觉 mmproj，关闭思考以降低延迟）：
    .\llama_server.ps1 -ModelPath D:\models\Qwen3.5-4B-Q4_K_M.gguf `
        -MmprojPath D:\models\mmproj-F16.gguf -Alias qwen3.5-4b -CtxSize 32768 -Reasoning off

  说明：
    - 需先安装/编译 llama.cpp，并把 llama-server.exe 加入 PATH 或用 -Exe 指定；
    - Qwen3.5 支持多模态，必须同时加载 --mmproj（文本专用可省略）；
    - 若使用旧版 llama.cpp，请先升级，Qwen3.5 需要较新版本；
    - --reasoning off 关闭默认思考，可降低延迟；需要推理时改为 on；
    - 参数以 `llama-server --help` 为准。
#>
param(
  [Parameter(Mandatory=$true)][string]$ModelPath,
  [string]$MmprojPath = "",
  [string]$Alias = "qwen3.5-4b",
  [int]$Port = 8080,
  [int]$CtxSize = 32768,
  [int]$GpuLayers = 99,
  [int]$Threads = 0,
  [ValidateSet("off","on","auto")][string]$Reasoning = "off",
  [string]$Exe = "llama-server",
  [string]$ExtraArgs = ""
)

$ErrorActionPreference = "Stop"
if (-not (Test-Path -LiteralPath $ModelPath)) { throw "模型文件不存在：$ModelPath" }
if ($MmprojPath -and -not (Test-Path -LiteralPath $MmprojPath)) { throw "mmproj 文件不存在：$MmprojPath" }
if (-not (Get-Command $Exe -ErrorAction SilentlyContinue)) {
  throw "找不到 $Exe。请安装 llama.cpp 或将 build\bin\Release 加入 PATH，或用 -Exe 指定完整路径。"
}

$argList = @(
  "--model", $ModelPath,
  "--alias", $Alias,
  "--host", "127.0.0.1",
  "--port", "$Port",
  "--ctx-size", "$CtxSize",
  "--n-gpu-layers", "$GpuLayers",
  "--jinja",
  "--reasoning", $Reasoning,
  "--flash-attn", "auto"
)
if ($MmprojPath) { $argList += @("--mmproj", $MmprojPath) }
if ($Threads -gt 0) { $argList += @("--threads", "$Threads") }
if ($ExtraArgs) { $argList += ($ExtraArgs -split '\s+' | Where-Object { $_ }) }

Write-Host "启动：$Exe $($argList -join ' ')" -ForegroundColor Cyan
Write-Host "API: http://127.0.0.1:$Port/v1  (Ctrl+C 停止)" -ForegroundColor Green
& $Exe @argList
