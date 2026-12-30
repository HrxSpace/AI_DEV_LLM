# 运行全部自动化测试（Windows PowerShell）
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
python -m unittest discover -s tests -v
