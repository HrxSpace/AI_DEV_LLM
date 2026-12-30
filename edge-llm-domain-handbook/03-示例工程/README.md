# 示例工程：从数据到端侧部署的最小可运行闭环

本目录是一套**纯标准库可运行**的最小示例，覆盖：
数据清洗/脱敏/切分 → 教师蒸馏数据生成 → 模型评测/延迟基准 → OpenAI 兼容客户端 → 图像/视频 VLM → 语音 ASR/LLM/TTS 流水线；另附训练、GGUF 量化与部署配置模板。

> 所有脚本都经过实际运行验证（Windows + Python 3.11，2026-12-29）；训练与量化脚本因当前环境无 GPU/llama.cpp，仅做语法与配置检查，使用前请按对应章节准备环境。

## 1. 目录结构

```
03-示例工程/
├─ README.md
├─ requirements-core.txt        # 核心脚本不需要第三方依赖（空文件说明）
├─ requirements-optional.txt    # 真实模型/训练/部署可选依赖
├─ run_tests.ps1 / run_tests.sh # 一键跑测试
├─ run_demo.ps1                 # 启动 Mock 服务并跑通评测/基准/语音/视觉（Windows）
├─ tools/
│  └─ memory_calc.py            # 端侧内存 / 理论吞吐估算器（内置 23 个模型 preset）
├─ data/
│  └─ prepare_dataset.py        # 归一化/清洗/PII/去重/分组切分/ShareGPT
├─ distill/
│  ├─ generate_distill_data.py  # OpenAI 兼容教师 API 批量生成（并发/重试/续跑/dry-run）
│  └─ build_distill_dataset.py  # 过滤、可选 <think> 合并、输出 SFT 数据
├─ eval/
│  ├─ eval_openai.py            # 领域金集评测（关键词/JSON/LLM-judge/CI）
│  └─ benchmark_endpoint.py     # 流式 TTFT / decode tok/s 基准
├─ deploy/
│  ├─ chat_client.py            # 极简文本/图片对话客户端
│  ├─ vision_pipeline.py        # 图片/视频抽帧 → VLM
│  ├─ voice_pipeline.py         # WAV/麦克风 → ASR → LLM → TTS
│  ├─ llama_server.ps1/.sh      # llama.cpp 启动脚本（Qwen3.5 + mmproj）
│  └─ vllm_serve.sh             # vLLM 启动脚本
├─ train/
│  ├─ llamafactory_qwen35_4b_lora.yaml
│  ├─ llamafactory_qwen35_4b_qlora.yaml
│  ├─ llamafactory_export.yaml
│  ├─ dataset_info.example.json
│  ├─ sft_unsloth_qwen35.py
│  └─ gkd_trl_qwen35.py
├─ quant/
│  └─ gguf_quantize.py          # HF → BF16 GGUF → 量化（可选 mmproj）
├─ samples/                     # 小型样例数据、图片、音频、已验证输出
├─ ubuntu-workbench/            # Ubuntu 单用户训练工作台启动工程（Advisor/Packs/脚本/systemd/Kaggle；独立 22 项测试）
└─ tests/
   ├─ mock_openai_server.py     # 离线 Mock OpenAI 服务（支持流式）
   ├─ mock_asr.py / mock_tts.py # 语音流水线 Mock 后端
   └─ test_tools.py             # 18 个单元/集成测试
```

## 2. 30 秒验证（不需要 GPU / 网络）

```powershell
cd E:\AI_WORK\AI_DEV_LLM\edge-llm-domain-handbook\03-示例工程
python -m unittest discover -s tests -v
```

预期：`Ran 18 tests ... OK`。最近一次运行结果见 `../05-验证与记录/unittest-output.txt`。

> Ubuntu 训练工作台是独立子工程，另有一套测试与验证：
> `cd ubuntu-workbench && python -m unittest discover -s advisor/tests -v`（22 项）；设计与操作见
> `../02-实战手册/14-Ubuntu单用户训练工作台设计与实施.md`，Kaggle 双 T4 + Cloudflare 见 `../02-实战手册/15-Kaggle双T4开发与Cloudflare发布.md`，快速开始见 `ubuntu-workbench/README.md`。

一键演示（Windows，会临时启动 Mock 服务，结束后自动关闭）：

```powershell
.\run_demo.ps1
```

## 3. 快速使用

### 3.1 估算目标设备内存

```powershell
# 列出内置模型
python tools\memory_calc.py --list
# Qwen3.5-4B：Q4_K_M / Q8_0 / BF16 在 8K、32K、128K 上下文下的内存
python tools\memory_calc.py --model qwen3.5-4b --quant Q4_K_M Q8_0 BF16 --ctx 8192 32768 131072
# 指定 102 GB/s 带宽估算理论吞吐，67 TFLOPS 估算 prefill
python tools\memory_calc.py --model qwen3.5-4b --quant Q4_K_M --ctx 32768 --bandwidth 102 --peak-tflops 67
```

> 输出为规划估算；真实速度必须用 `llama-bench` 或实际服务压测。Qwen3.5 只有 1/4 层是全局注意力，长上下文 KV 远小于传统模型。

### 3.2 清洗你的数据

```powershell
python data\prepare_dataset.py --input your_raw.jsonl --out-dir data_out --pii redact --near-dedup --emit both
```

- 支持 `messages` / `prompt+response` / `instruction+input+output` / `question+answer` / `conversations`；
- 输出 `train/val/test.jsonl`、`stats.json`、可选 ShareGPT JSON；
- `group` 字段用于分组切分，避免同一来源泄漏到不同集合。

### 3.3 用教师模型生成蒸馏数据

```powershell
$env:TEACHER_API_KEY = "sk-..."   # 仅从环境变量读取，不写入文件
python distill\generate_distill_data.py --input prompts.jsonl --output raw_distill.jsonl ^
    --base-url https://api.deepseek.com/v1 --model deepseek-chat --concurrency 8 --resume
python distill\build_distill_dataset.py --input raw_distill.jsonl --output sft_distill.jsonl
python data\prepare_dataset.py --input sft_distill.jsonl --out-dir data_out --emit both
```

- 教师端也可是本地 vLLM/llama-server：`--base-url http://127.0.0.1:8000/v1 --model <name>`，API Key 环境变量可设为任意非空值；
- 不确定数据流是否正常时加 `--dry-run`；
- 若教师返回 `reasoning_content`，默认丢弃；只有 chat template 匹配时才用 `--include-reasoning` 合并为 `<think>...</think>`。

### 3.4 评测与基准

```powershell
# 领域金集评测（可加 --judge 开启 LLM-as-judge）
python eval\eval_openai.py --gold samples\gold_domain.jsonl --base-url http://127.0.0.1:8080/v1 ^
    --model qwen3.5-4b --output-dir eval_out --temperature 0 --max-tokens 512
# 流式延迟与吞吐
python eval\benchmark_endpoint.py --base-url http://127.0.0.1:8080/v1 --model qwen3.5-4b ^
    --runs 3 --max-tokens 128 --output bench.json
```

### 3.5 图像/视频与语音

```powershell
python deploy\chat_client.py --base-url http://127.0.0.1:8080/v1 --model qwen3.5-4b --image photo.jpg "图里有什么？"
python deploy\vision_pipeline.py --base-url http://127.0.0.1:8080/v1 --model qwen3.5-4b ^
    --video sample.mp4 --fps 0.5 --max-frames 8 --prompt "按时间顺序总结视频事件。"
python deploy\voice_pipeline.py --wav input.wav --llm-base-url http://127.0.0.1:8080/v1 --llm-model qwen3.5-4b ^
    --asr-backend faster-whisper --asr-model small --tts-backend piper --piper-model zh_CN-huayan-medium.onnx
```

> 语音示例真实运行需要 `faster-whisper` / `qwen-asr` 或自定义 CLI，以及 `piper` / 自定义 TTS CLI；没有这些依赖时可用 `--asr-backend command --asr-command "..."` 接入任意本地工具，或先跑 `run_demo.ps1` 的 Mock 版本。

## 4. 真实环境依赖（可选）

```powershell
# 推理/评测（按需）
pip install -U huggingface_hub
pip install -U faster-whisper
pip install -U qwen-asr            # 需 PyTorch/CUDA，详见 Qwen3-ASR 官方文档
pip install -U piper-tts           # 或下载 piper 可执行文件与中文 voice 模型
pip install -U opencv-python-headless  # 视频抽帧（无 ffmpeg 时）
pip install -U sounddevice soundfile numpy  # 麦克风与播放

# 训练（按所选框架）
pip install -U "llamafactory[torch,metrics]"
# 或按 Unsloth 官方安装脚本安装 unsloth / unsloth_zoo / transformers v5
```

## 5. 已做验证与未验证边界

| 项目 | 状态 | 说明 |
| --- | --- | --- |
| `memory_calc.py` | 已运行 | 23 个 preset，输出 Markdown/CSV |
| 数据清洗/脱敏/切分 | 已运行 | 12 条样例 → 保留 9 条，精确/近似去重各 1，PII 命中 2 类 |
| 蒸馏数据生成 | 已运行（dry-run） | 并发、续跑、失败文件逻辑；未调用真实教师 API |
| 评测/基准 | 已运行 | 通过本地 Mock OpenAI 服务，覆盖流式/非流式、judge |
| 视觉流水线 | 已运行（Mock） | 图片 base64 → API；视频抽帧需 ffmpeg/opencv，未在本机实测 |
| 语音流水线 | 已运行（Mock 后端） | ASR/TTS 通过 command 后端验证；faster-whisper/piper 未在本机实测 |
| 训练配置/脚本 | 仅语法/配置检查 | 无 GPU 环境，未实际训练 |
| GGUF 转换/量化 | 仅语法检查 | 未安装 llama.cpp 与模型权重，命令以官方文档为准 |

## 6. 使用注意

- 所有 API Key 只从环境变量读取，不要把密钥写入配置或提交到版本库。
- 真实部署前请按 `04-模板与清单/` 中的检查清单逐项验收。
- 量化后的模型必须重新跑领域评测；不要只看文件大小或困惑度。
- 本目录中的 `samples/` 数据为人工编写的演示样例，不代表真实业务数据或真实模型输出。
