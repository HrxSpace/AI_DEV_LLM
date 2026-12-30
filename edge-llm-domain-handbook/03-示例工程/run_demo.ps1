# 一键演示（Windows）：启动 Mock OpenAI 服务 → 评测 → 基准 → 语音 → 视觉 → 关闭服务
# 用法：.\run_demo.ps1
$ErrorActionPreference = "Stop"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8; $OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}
Set-Location $PSScriptRoot
$port = 18081
$server = Start-Process python -ArgumentList "tests\mock_openai_server.py", "--port", "$port" -PassThru -WindowStyle Hidden
try {
  Start-Sleep -Milliseconds 900
  $base = "http://127.0.0.1:$port/v1"
  Write-Host "`n=== 1. 领域评测 ===" -ForegroundColor Cyan
  python eval\eval_openai.py --gold samples\gold_domain.jsonl --base-url $base --model mock-model --output-dir samples\eval_out --concurrency 2 --judge --judge-base-url $base --judge-model mock-judge
  Write-Host "`n=== 2. 流式基准 ===" -ForegroundColor Cyan
  python eval\benchmark_endpoint.py --base-url $base --model mock-model --runs 2 --max-tokens 128 --output samples\bench_out.json
  Write-Host "`n=== 3. 语音流水线（Mock ASR/TTS） ===" -ForegroundColor Cyan
  python deploy\voice_pipeline.py --wav samples\demo.wav --llm-base-url $base --llm-model mock-model --asr-backend command --asr-command "python tests/mock_asr.py {audio}" --tts-backend command --tts-command "python tests/mock_tts.py {out}" --output-wav samples\reply.wav --log samples\voice_out.json
  Write-Host "`n=== 4. 视觉流水线（Mock VLM） ===" -ForegroundColor Cyan
  python deploy\vision_pipeline.py --base-url $base --model mock-vlm --image samples\demo.png --prompt "请描述图片内容。" --output samples\vision_out.json
  Write-Host "`n全部演示完成。输出位于 samples\ 目录。" -ForegroundColor Green
} finally {
  Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue
}
