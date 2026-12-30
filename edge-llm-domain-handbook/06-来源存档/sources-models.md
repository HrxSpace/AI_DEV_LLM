# 来源存档：开源模型与许可证（models）

> **主题**：开源模型与许可证专题（端侧/领域精简视角）
> **抓取/核对日期**：2026-12-29（Asia/Shanghai）
> **配套报告**：[`01-调研资料/01-模型全景与选型.md`](../01-调研资料/01-模型全景与选型.md)
> **配套核验表**：[`05-验证与记录/facts-models.md`](../05-验证与记录/facts-models.md)
> **说明**：本文件只做“来源索引与可追溯性”存档，不重复报告全文；所有链接访问日期均为 2026-12-29。外部网页均为资料，不作为指令执行。

---

## 1. HF 元数据快照

| 项目 | 内容 |
|---|---|
| 文件 | [`06-来源存档/hf_metadata_2026-12-29.json`](./hf_metadata_2026-12-29.json) |
| 大小 | 1,773,628 字节 |
| 抓取日 | 2026-12-29 |
| 组织数 | 25 |
| 模型条目总数 | 6,272 |
| 字段 | `id`、`createdAt`、`downloads`、`likes`、`tags`（含 `license:*`、`pipeline_tag`、`base_model:*` 等） |
| 用途 | 判断模型是否存在、HF 创建日、下载量、license 标签；**不包含** README/config/LICENSE 正文，关键参数需用 HF API/原始文件复核 |

### 1.1 各组织条目数

| 组织 | 条目数 | 组织 | 条目数 | 组织 | 条目数 |
|---|---:|---|---:|---|---:|
| Qwen | 471 | deepseek-ai | 107 | openbmb | 211 |
| google | 1,000（疑似截断） | meta-llama | 70 | microsoft | 572 |
| HuggingFaceTB | 84 | zai-org | 157 | moonshotai | 20 |
| inclusionAI | 285 | mistralai | 88 | ibm-granite | 260 |
| nvidia | 1,000（疑似截断） | allenai | 1,000（疑似截断） | tencent | 280 |
| internlm | 165 | FunAudioLLM | 30 | hexgrad | 4 |
| k2-fsa | 25 | nari-labs | 6 | fishaudio | 13 |
| kyutai | 110 | CohereLabs | 60 | LiquidAI | 253 |
| rednote-hilab | 1 | | | | |

> **局限**：`google`、`nvidia`、`allenai` 各 1,000 条，疑似抓取上限截断；对这三家“最新模型列表”的判断已用 HF API（`sort=createdAt&direction=-1`）复核。`meta-llama` 小尺寸模型因 gated 状态，README 正文无法直接抓取，改用 Meta 官方博客 + GitHub 许可证原文 + HF API 元数据交叉验证。

---

## 2. 一级来源：模型卡、配置与许可证

### 2.1 Qwen

| # | 来源 | 类型 | 用于核实 | 链接 |
|---|---|---|---|---|
| Q1 | Qwen3.5-4B 模型卡 | HF README | 4B 参数/层数/上下文/思考/工具/许可 | https://huggingface.co/Qwen/Qwen3.5-4B |
| Q2 | Qwen3.5-4B config.json | HF config | 32 层、hidden 2560、16 Q 头/4 KV 头、262,144 ctx、混合层类型 | https://huggingface.co/Qwen/Qwen3.5-4B/blob/main/config.json |
| Q3 | Qwen3.5-0.8B 模型卡 | HF README | 0.87B、24 层、262,144、原型定位 | https://huggingface.co/Qwen/Qwen3.5-0.8B |
| Q4 | Qwen3.5-2B 模型卡 | HF README | 2.27B、262,144、工具调用命令 | https://huggingface.co/Qwen/Qwen3.5-2B |
| Q5 | Qwen3.5-9B 模型卡 | HF README | 9.65B、32 层、hidden 4096、1.01M 扩展 | https://huggingface.co/Qwen/Qwen3.5-9B |
| Q6 | Qwen3.5-27B 模型卡 | HF README | 27.78B、64 层、1.01M 扩展 | https://huggingface.co/Qwen/Qwen3.5-27B |
| Q7 | Qwen3.5-35B-A3B 模型卡 | HF README | 35.95B/3B、256 专家、8+1、Apache | https://huggingface.co/Qwen/Qwen3.5-35B-A3B |
| Q8 | Qwen3.5-122B-A10B 模型卡 | HF README | 125.09B、262,144→1.01M | https://huggingface.co/Qwen/Qwen3.5-122B-A10B |
| Q9 | Qwen3.5-397B-A17B 模型卡 | HF README | 403.40B、262,144→1.01M | https://huggingface.co/Qwen/Qwen3.5-397B-A17B |
| Q10 | Qwen3.5 官方博客 | 官方博客 | 201 语言、统一视觉-语言基础、Gated DeltaNet | https://qwen.ai/blog?id=qwen3.5 |
| Q11 | Qwen3.6-35B-A3B 模型卡 | HF README | 35.95B/3B、262,144→1.01M、Thinking Preservation | https://huggingface.co/Qwen/Qwen3.6-35B-A3B |
| Q12 | Qwen3.6-27B 模型卡 | HF README | 27.78B、262,144→1.01M | https://huggingface.co/Qwen/Qwen3.6-27B |
| Q13 | Qwen3.8-27B 模型卡 | HF README | 27.78B、262,144→1M、reasoning_effort、preserve_thinking | https://huggingface.co/Qwen/Qwen3.8-27B |
| Q14 | Qwen3.8-Flash-Next 模型卡 | HF README | 125B/6B+51B n-gram+4B MTP、512 专家、Qwen Community 1.0 | https://huggingface.co/Qwen/Qwen3.8-Flash-Next |
| Q15 | Qwen3.8-Flash-Next LICENSE | LICENSE 原文 | 1 亿 MAU/2000 万美元月收入、MaaS/AI Work Assistant 另授权 | https://huggingface.co/Qwen/Qwen3.8-Flash-Next/blob/main/LICENSE |
| Q16 | Qwen4-35B-A3B 模型卡 | HF README | 35B/3B+20B n-gram+2B MTP、1,048,576 ctx | https://huggingface.co/Qwen/Qwen4-35B-A3B |
| Q17 | Qwen4-35B-A3B config.json | HF config | 1,048,576、256 专家、top-8 | https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/main/config.json |
| Q18 | Qwen3-VL-8B-Instruct 模型卡 | HF README | 256K→1M、视觉 Agent、Instruct/Thinking、Apache | https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct |
| Q19 | Qwen2.5-VL-7B-Instruct 模型卡 | HF README | 默认 32,768 ctx、可调高、Apache | https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct |
| Q20 | Qwen2.5-VL-3B-Instruct LICENSE | LICENSE 原文 | 非商用、商用需申请、Built with Qwen | https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/blob/main/LICENSE |
| Q21 | Qwen3-Omni-30B-A3B-Instruct 模型卡 | HF README | 文/图/音/视→文+语音、license_name apache-2.0 | https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Instruct |
| Q22 | Qwen2.5-Omni-7B 模型卡 | HF README | Thinker-Talker、流式、license_name apache-2.0 | https://huggingface.co/Qwen/Qwen2.5-Omni-7B |
| Q23 | Qwen3-ASR-0.6B 模型卡 | HF README | 52 语言/方言、ForcedAligner、Apache | https://huggingface.co/Qwen/Qwen3-ASR-0.6B |
| Q24 | Qwen3-TTS-12Hz-0.6B-Base 模型卡 | HF README | 10 语言、3 秒克隆、97ms、Apache | https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base |
| Q25 | Qwen3.5-4B-Base 模型卡 | HF README | Base 版存在、Apache | https://huggingface.co/Qwen/Qwen3.5-4B-Base |
| Q26 | llama.cpp PR #19468 | GitHub PR | Qwen3.5 支持已合并（2026-02-09） | https://github.com/ggml-org/llama.cpp/pull/19468 |
| Q27 | Unsloth Qwen3.5 本地运行指南 | 第三方教程 | 社区 GGUF/本地运行生态 | https://unsloth.ai/docs/models/qwen3.5 |

### 2.2 DeepSeek

| # | 来源 | 类型 | 用于核实 | 链接 |
|---|---|---|---|---|
| D1 | DeepSeek-V4.1-Flash-1214 模型卡 | HF README | 1M ctx、视觉、工具/思考、MIT | https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214 |
| D2 | DeepSeek-V4.1-Flash 论文 | arXiv:2609.19969 | 552B 骨干、prefill 8B/decode 16B、890 bytes/token KV、45T token | https://arxiv.org/abs/2609.19969 |
| D3 | DeepSeek-V4 论文 | arXiv:2606.19348 | V4-Pro 1.6T/49B、V4-Flash 284B/13B、1M ctx | https://arxiv.org/abs/2606.19348 |
| D4 | DeepSeek-V4-Flash-0731 模型卡 | HF README | 官方版、DSpark、MIT | https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash-0731 |
| D5 | DeepSeek-V4-Pro-0813 模型卡 | HF README | GA 版、MIT | https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro-0813 |
| D6 | Cloudflare 变更日志（2026-12-14） | 第三方平台 | 552B 骨干、8B/16B 激活、价格、1017→1214 别名 | https://developers.cloudflare.com/changelog/post/2026-12-14-deepseek-v4.1-flash-1214-workers-ai |
| D7 | DeepSeek-OCR-2 模型卡 | HF README | 3.39B、Apache-2.0、动态分辨率、视觉 token 压缩 | https://huggingface.co/deepseek-ai/DeepSeek-OCR-2 |
| D8 | DeepSeek-OCR-2 config.json | HF config | 8192 ctx、12 层、hidden 1280 | https://huggingface.co/deepseek-ai/DeepSeek-OCR-2/blob/main/config.json |
| D9 | DeepSeek-OCR 模型卡 | HF README | 3.34B、MIT、Contexts Optical Compression | https://huggingface.co/deepseek-ai/DeepSeek-OCR |
| D10 | DeepSeek-OCR 论文 | HF Papers | arXiv:2510.18234 | https://huggingface.co/papers/2510.18234 |
| D11 | DeepSeek-R1 模型卡 | HF README | 蒸馏系列、商用与蒸馏声明、MIT | https://huggingface.co/deepseek-ai/DeepSeek-R1 |
| D12 | DeepSeek-R1-0528-Qwen3-8B 模型卡 | HF README | 8.19B、AIME 2024 86.0、tokenizer 注意 | https://huggingface.co/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B |

### 2.3 MiniCPM / LiquidAI / Gemma / Granite

| # | 来源 | 类型 | 用于核实 | 链接 |
|---|---|---|---|---|
| M1 | MiniCPM5-15B-A2.5B 模型卡 | HF README | 15B/2.5B、524,288、GGUF/MLX/LiteRT/GPTQ | https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B |
| M2 | MiniCPM5-2B 模型卡 | HF README | 2.52B、131,072、Apache | https://huggingface.co/openbmb/MiniCPM5-2B |
| M3 | MiniCPM-V-4.7-1B 模型卡 | HF README | 1B 级 VLM、GGUF、4x/16x 压缩、工具调用 | https://huggingface.co/openbmb/MiniCPM-V-4.7-1B |
| M4 | MiniCPM-V-4.7-1B config.json | HF config | 1.55B 权重、262,144 ctx、24 层、hidden 1024 | https://huggingface.co/openbmb/MiniCPM-V-4.7-1B/blob/main/config.json |
| M5 | MiniCPM-OCR-1.0 模型卡 | HF README | 1.3B、Real5-OmniDocBench 93.68（厂商） | https://huggingface.co/openbmb/MiniCPM-OCR-1.0 |
| M6 | MiniCPM-o-4_5 模型卡 | HF README | 9B、SigLip2+Whisper+CosyVoice2+Qwen3-8B、全双工 | https://huggingface.co/openbmb/MiniCPM-o-4_5 |
| L1 | LFM3-1.7B 模型卡 | HF README | 1.73B、256K、三角混合架构、推理默认 | https://huggingface.co/LiquidAI/LFM3-1.7B |
| L2 | LFM3-1.7B LICENSE | LICENSE 原文 | 年收入 $10M 阈值、专利授权、再分发 | https://huggingface.co/LiquidAI/LFM3-1.7B/blob/main/LICENSE |
| L3 | LFM3-VL-2B 模型卡 | HF README | 1.92B、128K、视觉/视频、GGUF/MLX/ONNX | https://huggingface.co/LiquidAI/LFM3-VL-2B |
| L4 | LFM3-Audio-2B 模型卡 | HF README | 2.00B、32K、音频编码器+LiquidCodec | https://huggingface.co/LiquidAI/LFM3-Audio-2B |
| L5 | LFM3-Omni-2B 模型卡 | HF README | 2.17B、32K、非推理、图像/音频/视频 | https://huggingface.co/LiquidAI/LFM3-Omni-2B |
| G1 | Gemma 4 E2B-it 模型卡 | HF README | 2.3B 有效/5.1B 含嵌入、128K、文/图/音、Apache | https://huggingface.co/google/gemma-4-E2B-it |
| G2 | Gemma 4 26B-A4B-it 模型卡 | HF README | 25.8B、256K、文/图、4B 激活 | https://huggingface.co/google/gemma-4-26B-A4B-it |
| G3 | Gemma 4 12B-it 模型卡 | HF README | 11.95B、256K、12B Unified 音视频 | https://huggingface.co/google/gemma-4-12B-it |
| G4 | Gemma 4 许可证文档 | 官方许可页 | Apache License 2.0 全文 | https://ai.google.dev/gemma/docs/gemma_4_license |
| G5 | Gemma 4 发布博客 | 官方博客 | 五尺寸、QAT、思考/函数调用 | https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/ |
| G6 | Gemma 4 E2B-it QAT q4_0 GGUF | HF 模型 | 官方 QAT 量化产物 | https://huggingface.co/google/gemma-4-E2B-it-qat-q4_0-gguf |
| B1 | Granite 4.2 8B 模型卡 | HF README | 8B、128K→512K、思考/工具、Apache、2026-08-25 | https://huggingface.co/ibm-granite/granite-4.2-8b |
| B2 | Granite Speech 5.0 2B 模型卡 | HF README | 2B、6 语言 ASR/AST、4096 ctx、2026-10-20 | https://huggingface.co/ibm-granite/granite-speech-5.0-2b |
| B3 | Granite Vision 5.0 4B 模型卡 | HF README | 4B、图表/表格/文档、2026-11-30 | https://huggingface.co/ibm-granite/granite-vision-5.0-4b |
| B4 | Granite Docling V2 2B 模型卡 | HF README | 2.48B、页面→结构化 | https://huggingface.co/ibm-granite/granite-docling-v2-2b |

### 2.4 Microsoft / AllenAI / HuggingFace / Meta / Mistral

| # | 来源 | 类型 | 用于核实 | 链接 |
|---|---|---|---|---|
| S1 | Aion-1.0-Instruct-2.3B 模型卡 | HF README | 2.29B、32K、MIT、8 语言、工具调用 | https://huggingface.co/microsoft/Aion-1.0-Instruct-2.3B |
| S2 | VibeVoice-ASR 模型卡 | HF README | 8.67B、60 分钟、64K、50+ 语言、MIT | https://huggingface.co/microsoft/VibeVoice-ASR |
| S3 | Olmo-3-7B-Instruct 模型卡 | HF README | 7B/32B、Apache、Instruct/Think | https://huggingface.co/allenai/Olmo-3-7B-Instruct |
| S4 | olmicro-2.7b-base 模型卡 | HF README | 275M–2.7B、65,536、Base、Apache | https://huggingface.co/allenai/olmicro-2.7b-base |
| S5 | Molmo3-4B 模型卡 | HF README | 4B、图/视频/3D/定位、Apache、2026-12 | https://huggingface.co/allenai/Molmo3-4B |
| S6 | SmolLM3-3B 模型卡 | HF README | 3B、64K/128K、双模式推理、Apache | https://huggingface.co/HuggingFaceTB/SmolLM3-3B |
| S7 | SmolVLM2-2.2B-Instruct 模型卡 | HF README | 2.25B、图/视频、Apache | https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct |
| S8 | Llama 3.2 发布博客 | 官方博客 | 1B/3B 文本、128K、剪枝+蒸馏、端侧 | https://ai.meta.com/blog/llama-3-2-connect-2024-vision-edge-mobile-devices/ |
| S9 | Llama 3.2 Community License | LICENSE 原文 | 700M MAU、Built with Llama、命名、AUP | https://github.com/meta-llama/llama-models/blob/main/models/llama3_2/LICENSE |
| S10 | Ministral 3 8B Instruct 2512 模型卡 | HF README | 8B、256K、Apache、视觉 0.4B、Instruct/Reasoning | https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512 |

### 2.5 Kimi / GLM / InternVL / NVIDIA / Cohere / 腾讯 / Ling

| # | 来源 | 类型 | 用于核实 | 链接 |
|---|---|---|---|---|
| K1 | Kimi-VL-A3B-Thinking-2506 模型卡 | HF README | 16.41B、2.8B 激活、MIT、320 万像素 | https://huggingface.co/moonshotai/Kimi-VL-A3B-Thinking-2506 |
| K2 | Kimi-VL 技术报告 | arXiv:2504.07491 | 2.8B 激活、长上下文/视频 | https://arxiv.org/pdf/2504.07491v3 |
| K3 | Kimi-Audio-7B-Instruct 模型卡 | HF README | 9.77B、音频、MIT（Qwen2.5 部分 Apache-2.0） | https://huggingface.co/moonshotai/Kimi-Audio-7B-Instruct |
| Z1 | GLM-4.6V-Flash 模型卡 | HF README | 10.29B、128K、MIT、视觉工具调用 | https://huggingface.co/zai-org/GLM-4.6V-Flash |
| Z2 | GLM-4.7-Flash 模型卡 | HF README | 31.2B、MoE lite、MIT | https://huggingface.co/zai-org/GLM-4.7-Flash |
| Z3 | GLM-4.7-Flash config.json | HF config | 202,752 ctx、47 层、hidden 2048、top-4 | https://huggingface.co/zai-org/GLM-4.7-Flash/blob/main/config.json |
| Z4 | GLM-OCR 模型卡 | HF README | 0.9B、MIT、PP-DocLayoutV3 Apache-2.0 | https://huggingface.co/zai-org/GLM-OCR |
| Z5 | GLM-ASR-Nano-2512 模型卡 | HF README | 1.5B、MIT、中文方言 | https://huggingface.co/zai-org/GLM-ASR-Nano-2512 |
| I1 | InternVL3.5-4B-HF 模型卡 | HF README | 4.73B、Apache、SFT 32K、DvD | https://huggingface.co/OpenGVLab/InternVL3_5-4B-HF |
| N1 | Nemotron 3.5 Bolt E2B 模型卡 | HF README | 5B/2B、64K、OpenMDW-1.1、源自 Gemma 4 E2B | https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-E2B-BF16 |
| N2 | Dory2.0-4B 模型卡 | HF README | 4B、256K、循环层、OpenMDW-1.1 | https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16 |
| N3 | OpenMDW 1.1 许可文本 | 许可原文 | 宽松使用、专利/版权诉讼终止、不限制输出 | https://openmdw.ai/license/1-1/ |
| C1 | North-Micro-Vision-Instruct 模型卡 | HF README | 2.4B、128K/8K、Apache、非推理、无工具调用 | https://huggingface.co/CohereLabs/North-Micro-Vision-Instruct |
| T1 | WePocketModel1.0-2B 模型卡 | HF README | 2.23B、4.47GB BF16、Apache、VLM+embedding | https://huggingface.co/tencent/WePocketModel1.0-2B |
| T2 | HunyuanOCR 模型卡 | HF README | 1.12B、OCR、Hunyuan Community License | https://huggingface.co/tencent/HunyuanOCR |
| T3 | HunyuanOCR LICENSE | LICENSE 原文 | 排除欧盟/英国/韩国、1 亿 MAU、不得改进其他模型 | https://huggingface.co/tencent/HunyuanOCR/blob/main/LICENSE |
| T4 | Hy-MT3-1.8B 模型卡 | HF README | 1.79B、102 语言、8K ctx、Apache | https://huggingface.co/tencent/Hy-MT3-1.8B |
| A1 | Ling-mini-2.0 模型卡 | HF README | 16.26B/1.43B、128K、MIT、1/32 激活 | https://huggingface.co/inclusionAI/Ling-mini-2.0 |

---

## 3. 二级/辅助来源

| 来源 | 类型 | 用途 | 备注 |
|---|---|---|---|
| Cloudflare Workers AI 变更日志 | 第三方平台公告 | DeepSeek-V4.1-Flash-1214 上线、552B 骨干、8B/16B 激活、价格、别名 | 与 arXiv 论文口径互相印证；价格仅代表该平台 2026-12-14 时点 |
| Unsloth Qwen3.5 指南 | 第三方教程 | Qwen3.5 本地运行与社区 GGUF | 不用于核实官方参数/许可；仅作生态证据 |
| 社区 GGUF 仓库（如 Qwen3.5-27B GGUF） | 第三方量化 | 对照 Q4 体积估算（27B Q4_K_M 约 16.8GB） | 第三方转换，质量与许可需自行核对；仅用于估算校验 |
| 搜索引擎摘要（Kimi-VL 128K、Qwen3.5 GGUF 等） | 搜索索引 | 辅助发现线索 | 关键结论已回到 README/论文/API 核实；未核实项列入报告“待核实” |

> 说明：本报告没有采用任何“媒体评测排名”作为核心数据；媒体/第三方内容仅用于发现线索和对照价格/体积。

---

## 4. 复核命令（可复现）

### 4.1 查询 HF 模型元数据 / 参数计数 / 许可字段

```powershell
# 单模型：参数计数、license 字段、创建日、pipeline
$o = (Invoke-WebRequest "https://huggingface.co/api/models/Qwen/Qwen3.5-4B").Content | ConvertFrom-Json
$o.safetensors.total
$o.cardData.license
$o.cardData.license_name
$o.createdAt
$o.pipeline_tag

# 按组织列最新模型（可用于检查“是否有更新”）
(Invoke-WebRequest "https://huggingface.co/api/models?author=Qwen&sort=createdAt&direction=-1&limit=1000").Content | ConvertFrom-Json |
  Select-Object id, createdAt, @{n='license';e={($_.tags | Where-Object {$_ -like 'license:*'}) -join ';'}}
```

### 4.2 读取 config.json / README / LICENSE 原文

```powershell
$id = "Qwen/Qwen3.5-4B"
(Invoke-WebRequest "https://huggingface.co/$id/raw/main/config.json").Content
(Invoke-WebRequest "https://huggingface.co/$id/raw/main/README.md").Content
(Invoke-WebRequest "https://huggingface.co/$id/raw/main/LICENSE").Content
```

### 4.3 查询元数据快照

```powershell
$j = Get-Content "E:\AI_WORK\AI_DEV_LLM\edge-llm-domain-handbook\06-来源存档\hf_metadata_2026-12-29.json" -Raw | ConvertFrom-Json
# 列出 Qwen3.5 系列
$j.Qwen | Where-Object { $_.id -match 'Qwen3\.5' } | Sort-Object createdAt -Descending |
  Select-Object id, createdAt, downloads, @{n='license';e={($_.tags | Where-Object {$_ -like 'license:*'}) -join ';'}}
```

### 4.4 本次抓取的关键判断规则

1. **是否存在**：以 HF API 返回 200 为准；gated 模型可能返回 401（如部分 Llama 仓库），需人工确认。
2. **参数**：`safetensors.total` 为权重计数；卡面“总参/激活”与 HF 计数不一致时两者并列，不强行统一。
3. **日期**：`createdAt` 作为“HF 公开可用日”；官方博客/论文日期另列。
4. **许可**：同时看 `cardData.license`、`cardData.license_name`、README YAML 与 LICENSE 原文；`license: other` 必须读 `license_name` 指向的文本。
5. **模态**：`pipeline_tag` 只作初筛（如 `image-text-to-text` 不保证视频、不保证音频），最终以 README“Type/Input/Output/Supported Modalities”为准。
6. **上下文**：优先 `config.json` 的 `max_position_embeddings`；README 的“可扩展”单独标注；不把“训练上下文”当作“部署默认上下文”。
7. **量化体积**：统一用公式估算（BF16×2.0、Q8×1.05、Q4×0.6 GB/十亿参），并明确未计 KV/视觉编码器/运行时；仅用于一阶筛选。

---

## 5. 覆盖情况与缺口

### 5.1 已覆盖（按任务清单核对）

- Qwen3.5 全尺寸（0.8B/2B/4B/9B/27B/35B-A3B/122B-A10B/397B-A17B）与 Base（快照可见 0.8B/2B/4B/9B/35B-A3B）
- Qwen3.6-27B/35B-A3B；Qwen3.8-27B、Qwen3.8-Flash-Next；Qwen4-35B-A3B
- Qwen3-VL（2B/4B/8B/30B-A3B/32B/235B）；Qwen3-Omni / Qwen2.5-Omni；Qwen3-ASR-0.6B/1.7B；Qwen3-TTS；Qwen2.5-VL（3B/7B/32B/72B）
- DeepSeek V4.1-Flash-1214/1017、V4-Pro-0813、V4-Flash-0731、V4 系列；DeepSeek-OCR-2/OCR；R1 蒸馏全尺寸 + R1-0528-Qwen3-8B
- MiniCPM5-15B-A2.5B、MiniCPM5-2B/1B、MiniCPM-V-4.7-1B/35B-A3B、MiniCPM-OCR-1.0、MiniCPM-o-4.5
- LFM3-1.7B / VL-2B / Audio-2B / Omni-2B；d1-2B/d1-Omni-2B
- Gemma 4 E2B/E4B/12B/26B-A4B/31B + QAT
- Granite 4.2 3B/8B/30B、Speech 5.0 2B、Vision 5.0 4B、Docling v2 2B
- Microsoft Aion-1.0-Instruct-2.3B、VibeVoice-ASR（含 Streaming/BitNet）
- AllenAI Olmo 3 / Olmo 3.1、olmicro、Molmo3
- SmolLM3-3B / SmolVLM2
- Llama 3.2 1B/3B；Ministral 3 3B/8B/14B
- Kimi-VL-A3B / Kimi-Audio-7B；GLM-4.6V-Flash / GLM-OCR / GLM-ASR-Nano / GLM-4.7-Flash
- InternVL3.5（1B–241B）；Nemotron 3.5 Bolt E2B / Dory2.0-4B；North-Micro-Vision；WePocket 2B/4B；HunyuanOCR；Hy-MT3；Ling-mini-2.0

### 5.2 缺口/待补

| 缺口 | 原因 | 建议补充方式 |
|---|---|---|
| 122B/397B 的 HH README 逐条复核 | 本次按系列卡核对，未逐份打开 | 下次直接抓 122B/397B README/config |
| Qwen3.8-Flash-Next 技术报告 | 未找到独立论文 | 关注 Qwen 官方博客/arXiv |
| Qwen3-Omni LICENSE 文件 | HF 仓库 404 | 查 Qwen 官方 GitHub/ModelScope |
| Qwen2.5-VL-72B 许可原文 | `other/qwen` 未展开 | 打开 LICENSE 全文 |
| MiniCPM-V-4.7-35B / MiniCPM-o-4.5 上下文 | 卡面未给出明确数字 | 抓 config.json / 技术报告 |
| Llama 3.2 config 逐字复核 | gated 401 | 申请访问后核对 config |
| Kimi-VL 128K 上下文 | 仅二手/摘要 | 抓 README 全文或技术报告 |
| VibeVoice-ASR-BitNet 骨干 | 参数计数异常 | 读模型卡/技术报告 |
| Dory2.0 框架合入状态 | PR/兼容分支 | 观察 vLLM/llama.cpp 主线 |
| 各模型在 RK3588/Jetson/树莓派/NPU 的实测 | 本次仅桌面/云端检索，无真机 | 见部署/嵌入式分册与后续实测 |

---

## 6. 来源分级与引用约定

| 等级 | 定义 | 本报告中的例子 |
|---|---|---|
| A（一级） | 官方模型卡/config/LICENSE/官方博客/论文 | HF README、config.json、LICENSE、arXiv、Meta/Google/Qwen/DeepSeek 官方博客 |
| B（准一级） | 平台/云厂商官方文档、官方 GitHub | Cloudflare 变更日志、llama.cpp PR、OpenMDW 许可页 |
| C（二级） | 媒体、聚合站、第三方教程、社区 GGUF | Unsloth 教程、社区 GGUF、搜索摘要 |
| D（估算/推断） | 本报告基于公式或命名规则的推算 | Q4 体积、激活参数推断、端侧判断 |

引用约定：正文脚注编号指向本报告脚注定义；本文件是更完整的来源索引。A 级来源用于关键数字；B 级用于部署/价格/生态；C 级只作线索；D 级明确标注“估算/推断”。

---

## 7. 版本与更新记录

| 日期 | 变更 |
|---|---|
| 2026-12-29 | 初版：抓取 HF 元数据快照、85+ 模型 API/config/README/LICENSE、DeepSeek/Qwen 论文与官方博客、Gemma 4 许可页、LFM/Llama/Hunyuan/OpenMDW/Qwen LICENSE 原文 |

> 维护提醒：2027 年复用前，优先复核 Qwen Community License 版本、LFM Open License 条款、Gemma 后续许可、DeepSeek V5/V4.2、以及各模型是否补齐官方 GGUF/LiteRT/QNN 产物。
