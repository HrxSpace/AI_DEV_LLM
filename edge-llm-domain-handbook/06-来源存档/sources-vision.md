# 视觉/视频/OCR 来源存档（sources-vision）

> 对应报告：`01-调研资料/07-视觉与视频理解.md`；事实记录：`05-验证与记录/facts-vision.md`
> 访问日期：2026-12-29
> 原则：优先一级来源（模型卡、官方文档、GitHub、论文、许可证原文）；二级来源只做交叉参考。核心模型卡/仓库/部署文档已实际访问；部分基准论文、第三方与许可证链接为引用链接，未逐篇打开正文（见 §8 覆盖缺口）。

## 1. 说明

- 本文件是“来源索引”，不复制全文；模型卡的关键字段（参数、上下文、许可、基准）已在 `facts-vision.md` 中逐条登记。
- “HF 创建日期”来自本地快照 `06-来源存档/hf_metadata_2026-12-29.json` 的 `createdAt`，仅代表仓库创建时间，不等于论文/博客发布日期。
- “类型”分为：官方模型卡、官方文档、官方仓库、论文、官方部署文档、许可证、第三方、本地快照。
- 未在快照中的模型（如 OpenGVLab、PaddlePaddle、rednote-hilab、moondream）通过 HF 页面/API 直接核实。

## 2. 官方模型卡（Hugging Face）

| 编号 | 模型 | 链接 | HF 创建日期 | 类型 | 用于 |
|---|---|---|---|---|---|
| S01 | Qwen3.5-4B | https://huggingface.co/Qwen/Qwen3.5-4B | 2026-02-27 | 官方模型卡 | 参数/上下文/基准/用法 |
| S02 | Qwen3.5-0.8B | https://huggingface.co/Qwen/Qwen3.5-0.8B | 2026-02-28 | 官方模型卡 | 小尺寸基准/量化 |
| S03 | Qwen3.5-2B | https://huggingface.co/Qwen/Qwen3.5-2B | 2026-02-28 | 官方模型卡 | 小尺寸基准 |
| S04 | Qwen3.5-9B | https://huggingface.co/Qwen/Qwen3.5-9B | 2026-02-27 | 官方模型卡 | 9B 基准 |
| S05 | Qwen3.5-27B | https://huggingface.co/Qwen/Qwen3.5-27B | 2026-02-24 | 官方模型卡 | 27B 基准/对照表 |
| S06 | Qwen3.5-35B-A3B | https://huggingface.co/Qwen/Qwen3.5-35B-A3B | 2026-02-24 | 官方模型卡 | MoE 对照 |
| S07 | Qwen3.6-27B | https://huggingface.co/Qwen/Qwen3.6-27B | 2026-04-21 | 官方模型卡 | 3.6 视觉基准 |
| S08 | Qwen3.8-27B | https://huggingface.co/Qwen/Qwen3.8-27B | 2026-08-05 | 官方模型卡 | 3.8 视觉/长视频 |
| S09 | Qwen4-35B-A3B | https://huggingface.co/Qwen/Qwen4-35B-A3B | 2026-12-03 | 官方模型卡 | 1M 上下文/架构 |
| S10 | Qwen3-VL-2B-Instruct | https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct | 2025-10-19 | 官方模型卡 | 2B 对照 |
| S11 | Qwen3-VL-4B-Instruct | https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct | 2025-10-11 | 官方模型卡 | 4B 特性 |
| S12 | Qwen3-VL-8B-Instruct | https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct | 2025-10-11 | 官方模型卡 | 8B 体积 |
| S13 | Qwen3-VL-30B-A3B-Instruct | https://huggingface.co/Qwen/Qwen3-VL-30B-A3B-Instruct | 2025-09-30 | 官方模型卡 | 30B-A3B 基准 |
| S14 | Qwen3-VL-32B-Instruct | https://huggingface.co/Qwen/Qwen3-VL-32B-Instruct | 2025-10-19 | 官方模型卡 | 32B 体积 |
| S15 | Qwen3-VL-235B-A22B-Instruct | https://huggingface.co/Qwen/Qwen3-VL-235B-A22B-Instruct | 2025-09-22 | 官方模型卡 | 235B 对照 |
| S16 | Qwen2.5-VL-3B-Instruct | https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct | 2025-01-26 | 官方模型卡 | 上一代/许可 |
| S17 | Qwen2.5-VL-7B-Instruct | https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct | 2025-01-26 | 官方模型卡 | 上一代/许可 |
| S18 | Qwen3-Omni-30B-A3B-Instruct | https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Instruct | 2025-09-20 | 官方模型卡 | 音频/视频组合 |
| S19 | DeepSeek-OCR-2 | https://huggingface.co/deepseek-ai/DeepSeek-OCR-2 | 2026-01-27 | 官方模型卡 | OCR/视觉 token |
| S20 | DeepSeek-OCR | https://huggingface.co/deepseek-ai/DeepSeek-OCR | 2025-10-17 | 官方模型卡 | 光学压缩 |
| S21 | MiniCPM-V-4.7-1B | https://huggingface.co/openbmb/MiniCPM-V-4.7-1B | 2026-10-06 | 官方模型卡 | 端侧 1B |
| S22 | MiniCPM-V-4.7-35B-A3B | https://huggingface.co/openbmb/MiniCPM-V-4.7-35B-A3B | 2026-10-07 | 官方模型卡 | MoE 端侧 |
| S23 | MiniCPM-OCR-1.0 | https://huggingface.co/openbmb/MiniCPM-OCR-1.0 | 2026-10-21 | 官方模型卡 | OCR |
| S24 | LFM3-VL-2B | https://huggingface.co/LiquidAI/LFM3-VL-2B | 2026-10-19 | 官方模型卡 | 2B 视觉/许可 |
| S25 | LFM3-Omni-2B | https://huggingface.co/LiquidAI/LFM3-Omni-2B | 2026-10-21 | 官方模型卡 | 端侧 Omni |
| S26 | Gemma 4 E2B-it | https://huggingface.co/google/gemma-4-E2B-it | 2026-03-02 | 官方模型卡 | Gemma 4 参数/基准 |
| S27 | Gemma 4 E4B-it | https://huggingface.co/google/gemma-4-E4B-it | 2026-03-02 | 官方模型卡 | Gemma 4 参数 |
| S28 | Gemma 4 12B-it | https://huggingface.co/google/gemma-4-12B-it | 2026-05-23 | 官方模型卡 | encoder-free |
| S29 | Gemma 4 26B-A4B-it | https://huggingface.co/google/gemma-4-26B-A4B-it | 2026-03-11 | 官方模型卡 | MoE |
| S30 | Gemma 4 31B-it | https://huggingface.co/google/gemma-4-31B-it | 2026-03-11 | 官方模型卡 | Dense |
| S31 | InternVL3_5-4B | https://huggingface.co/OpenGVLab/InternVL3_5-4B | 未在快照 | 官方模型卡 | 视觉 token 压缩 |
| S32 | InternVL3_5-4B-Flash | https://huggingface.co/OpenGVLab/InternVL3_5-4B-Flash | 未在快照 | 官方模型卡 | 64 token 压缩 |
| S33 | Molmo3-4B | https://huggingface.co/allenai/Molmo3-4B | 2026-11-24 | 官方模型卡 | grounding/分割 |
| S34 | Molmo3-8B | https://huggingface.co/allenai/Molmo3-8B | 2026-12-02 | 官方模型卡 | grounding/分割 |
| S35 | SmolVLM2-2.2B-Instruct | https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct | 2025-02-08 | 官方模型卡 | 轻量视频基线 |
| S36 | GLM-4.6V-Flash | https://huggingface.co/zai-org/GLM-4.6V-Flash | 2025-12-07 | 官方模型卡 | 9B 级 VLM |
| S37 | GLM-OCR | https://huggingface.co/zai-org/GLM-OCR | 2026-01-30 | 官方模型卡 | OCR |
| S38 | Granite Vision 5.0 4B | https://huggingface.co/ibm-granite/granite-vision-5.0-4b | 2026-10-14 | 官方模型卡 | 文档/图表 |
| S39 | Granite Docling v2 2B | https://huggingface.co/ibm-granite/granite-docling-v2-2b | 2026-11-23 | 官方模型卡 | DocLang/文档 |
| S40 | PaddleOCR-VL-1.6 | https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6 | 未在快照 | 官方模型卡 | OCR SOTA |
| S41 | PaddleOCR-VL | https://huggingface.co/PaddlePaddle/PaddleOCR-VL | 未在快照 | 官方模型卡 | 109 语言/架构 |
| S42 | dots.ocr | https://huggingface.co/rednote-hilab/dots.ocr | 未在快照 | 官方模型卡 | OCR 基准 |
| S43 | Moondream 3 (Preview) | https://huggingface.co/moondream/moondream3-preview | 未在快照 | 官方模型卡 | 许可/参数 |
| S44 | Phi-4-multimodal-instruct | https://huggingface.co/microsoft/Phi-4-multimodal-instruct | 2025-02-24 | 官方模型卡 | 图/音/文 |
| S45 | Kimi-VL-A3B-Thinking-2506 | https://huggingface.co/moonshotai/Kimi-VL-A3B-Thinking-2506 | 2025-06-21 | 官方模型卡 | 16B-A3B |
| S46 | Mistral Small 4 | https://huggingface.co/mistralai/Mistral-Small-4-119B-2603 | 2026-01-23 | 官方模型卡 | 119B-A6B |
| S47 | VideoLLaMA3-2B | https://huggingface.co/DAMO-NLP-SG/VideoLLaMA3-2B | 未在快照 | 官方模型卡 | 视频专用 |
| S48 | VideoLLaMA3-7B | https://huggingface.co/DAMO-NLP-SG/VideoLLaMA3-7B | 未在快照 | 官方模型卡 | 视频专用 |

## 3. 官方文档 / 仓库

| 编号 | 名称 | 链接 | 类型 | 用于 |
|---|---|---|---|---|
| S49 | Qwen3-VL GitHub | https://github.com/QwenLM/Qwen3-VL | 官方仓库 | 特性/内存表/示例 |
| S50 | Qwen3.5 GitHub | https://github.com/QwenLM/Qwen3.5 | 官方仓库 | 系列说明 |
| S51 | Qwen3-Omni GitHub | https://github.com/QwenLM/Qwen3-Omni | 官方仓库 | Omni 用法 |
| S52 | MiniCPM-V GitHub | https://github.com/OpenBMB/MiniCPM-V | 官方仓库 | 端侧/量化 |
| S53 | Gemma 4 官方文档 | https://ai.google.dev/gemma/docs/gemma-4 | 官方文档 | 参数/内存/量化 |
| S54 | Gemma 3n 官方文档 | https://ai.google.dev/gemma/docs/gemma-3n | 官方文档 | PLE/MatFormer/音频 |
| S55 | PaddleOCR GitHub | https://github.com/PaddlePaddle/PaddleOCR | 官方仓库 | PP-OCRv6/PP-StructureV3 |
| S56 | PaddleOCR 文档 | https://www.paddleocr.ai/ | 官方文档 | 安装/管线 |
| S57 | MinerU GitHub | https://github.com/opendatalab/MinerU | 官方仓库 | 2.5/Basic/许可 |
| S58 | Docling GitHub | https://github.com/docling-project/docling | 官方仓库 | 文档解析编排 |
| S59 | Surya GitHub | https://github.com/datalab-to/surya | 官方仓库 | OCR/版面/许可 |
| S60 | Ultralytics GitHub | https://github.com/ultralytics/ultralytics | 官方仓库 | YOLO26/许可 |
| S61 | RF-DETR GitHub | https://github.com/roboflow/rf-detr | 官方仓库 | RF-DETR/许可 |
| S62 | RT-DETR GitHub | https://github.com/lyuwenyu/RT-DETR | 官方仓库 | RT-DETR/RT-DETRv4 |
| S63 | Grounding DINO GitHub | https://github.com/IDEA-Research/GroundingDINO | 官方仓库 | 开放词表检测 |
| S64 | SAM 3 GitHub | https://github.com/facebookresearch/sam3 | 官方仓库 | SAM 3/3.1/许可 |
| S65 | VideoLLaMA3 GitHub | https://github.com/DAMO-NLP-SG/VideoLLaMA3 | 官方仓库 | 视频模型 |
| S66 | llama.cpp 多模态文档 | https://github.com/ggml-org/llama.cpp/blob/master/docs/multimodal.md | 官方文档 | mmproj/支持模型 |
| S67 | llama.cpp PR #31619 | https://github.com/ggml-org/llama.cpp/pull/31619 | 官方仓库 | Qwen3-VL 视频 prompt |
| S68 | llama.cpp issue #32316 | https://github.com/ggml-org/llama.cpp/issues/32316 | 官方仓库 | IMROPE 缓存复用 |
| S69 | llama.cpp issue #29251 | https://github.com/ggml-org/llama.cpp/issues/29251 | 官方仓库 | 视觉 embedding 精度 |
| S70 | llama.cpp issue #29629 | https://github.com/ggml-org/llama.cpp/issues/29629 | 官方仓库 | CUDA FA 图像 embedding |
| S71 | vLLM Qwen3.5 Recipe | https://docs.vllm.ai/projects/recipes/en/latest/Qwen/Qwen3.5.html | 官方部署文档 | 命令/多模态优化 |
| S72 | vLLM Qwen3-VL Recipe | https://docs.vllm.ai/projects/recipes/en/latest/Qwen/Qwen3-VL.html | 官方部署文档 | 命令/视频限制 |
| S73 | RKLLM GitHub | https://github.com/airockchip/rknn-llm | 官方仓库 | RK3588/RKLLM |
| S74 | OpenVINO GenAI VLM | https://openvinotoolkit.github.io/openvino.genai/docs/use-cases/visual-processing/ | 官方文档 | VLMPipeline |
| S75 | Ollama qwen3.5 | https://ollama.com/library/qwen3.5 | 官方模型库 | Ollama 支持 |
| S76 | MLC LLM GitHub | https://github.com/mlc-ai/mlc-llm | 官方仓库 | MLC 平台 |
| S77 | Granite Vision 5.0 Demo | https://huggingface.co/spaces/ibm-granite/granite-vision-5.0-4b | 官方 Space | 基准交互 |
| S78 | OmniDocBench GitHub | https://github.com/opendatalab/OmniDocBench | 官方仓库 | 文档评测 |
| S79 | PaddleOCR-VL 文档 | https://www.paddleocr.ai/latest/en/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.6.html | 官方文档 | 1.6 用法 |

## 4. 论文

| 编号 | 论文 | 链接 | 类型 | 用于 |
|---|---|---|---|---|
| S80 | DeepSeek-OCR: Contexts Optical Compression | https://arxiv.org/abs/2510.18234 | 论文 | 97%/<10×、100 token、20 万页/天 |
| S81 | DeepSeek-OCR 2: Visual Causal Flow | https://arxiv.org/abs/2601.20552 | 论文 | DeepEncoder V2/+3.73% |
| S82 | Qwen3-VL Technical Report（如引用） | https://arxiv.org/abs/2511.21631 | 论文 | 背景（未直接引用具体数字） |
| S83 | MMMU | https://arxiv.org/abs/2311.16502 | 论文 | 基准定义 |
| S84 | MMBench | https://arxiv.org/abs/2307.06281 | 论文 | 基准定义 |
| S85 | OCRBench | https://arxiv.org/abs/2305.07895 | 论文 | 基准定义 |
| S86 | DocVQA | https://arxiv.org/abs/2007.00398 | 论文 | 基准定义 |
| S87 | ChartQA | https://arxiv.org/abs/2203.10244 | 论文 | 基准定义 |
| S88 | TextVQA | https://arxiv.org/abs/1904.08920 | 论文 | 基准定义 |
| S89 | Video-MME | https://arxiv.org/abs/2405.21075 | 论文 | 基准定义 |
| S90 | MVBench | https://arxiv.org/abs/2311.17005 | 论文 | 基准定义 |
| S91 | HallusionBench | https://arxiv.org/abs/2310.14566 | 论文 | 基准定义 |
| S92 | RealWorldQA | https://x.ai/news/grok-1-5v | 官方博客/数据集 | 基准定义（以数据集卡为准） |
| S93 | RF-DETR | https://arxiv.org/abs/2511.09554 | 论文 | RF-DETR |
| S94 | SAM 3 | https://ai.meta.com/research/publications/sam-3-segment-anything-with-concepts/ | 官方论文页 | SAM 3 |
| S95 | Grounding DINO | https://arxiv.org/abs/2303.05499 | 论文 | 开放词表检测 |
| S96 | LLaVA-UHD v4（MiniCPM 引用） | https://github.com/THUMAI-Lab/LLaVA-UHD-v4 | 仓库 | 视觉 token 压缩 |
| S97 | Qwen3.5 技术报告（若发布） | 待核实 | — | 未找到官方 arXiv 编号 |

> 注：S82、S97 等“背景引用”未用于本报告的具体数字；具体数字均来自模型卡/论文摘要。

## 5. 许可证原文

| 编号 | 许可 | 链接 | 用于 |
|---|---|---|---|
| S98 | Moondream 3 LICENSE（BSL 1.1） | https://huggingface.co/moondream/moondream3-preview/blob/main/LICENSE.md | 商用限制 |
| S99 | LFM Open License v1.0 | https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/main/LICENSE | 年营收阈值 |
| S100 | SAM License | https://github.com/facebookresearch/sam3/blob/main/LICENSE | 贸易管制/军事禁用 |
| S101 | MinerU LICENSE | https://github.com/opendatalab/MinerU/blob/master/LICENSE.md | Apache+附加条件 |
| S102 | Ultralytics LICENSE | https://github.com/ultralytics/ultralytics/blob/main/LICENSE | AGPL-3.0 |
| S103 | Qwen3.5-4B LICENSE | https://huggingface.co/Qwen/Qwen3.5-4B/blob/main/LICENSE | Apache-2.0 |
| S104 | Gemma 4 license | https://ai.google.dev/gemma/docs/gemma_4_license | Gemma 条款 |
| S105 | Qwen3-Omni LICENSE | https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Instruct/blob/main/LICENSE | 以原文为准 |

## 6. 第三方/聚合（仅交叉参考）

| 编号 | 来源 | 链接 | 用于 | 备注 |
|---|---|---|---|---|
| S106 | Abaka：DeepSeek-OCR 2 OmniDocBench | https://www.abaka.ai/blog/deepseek-ocr2-omnidocbench-v15 | 91.09 第三方汇总 | 非官方，需谨慎 |
| S107 | Novita：DeepSeek-OCR-2 91.09% | https://linkedin.com/posts/novita-ai-labs_deepseek-ocr-2-is-now-live-on-novita-activity-7423012339211325440-Sx0P | 91.09 交叉参考 | 第三方 |
| S108 | IDP Software：DeepSeek-OCR 2 91.09 | https://idp-software.com/vendors/deepseek-ocr | 91.09 交叉参考 | 第三方 |
| S109 | Ollama qwen3.5 搜索摘要 | 见 S75 | vision/tools/thinking/尺寸 | 官方页面摘要 |
| S110 | Ultralytics 文档中文站 | https://docs.ultralytics.com/zh | YOLO26 背景 | 官方文档镜像 |

## 7. 本地存档

| 编号 | 文件 | 说明 |
|---|---|---|
| S111 | `06-来源存档/hf_metadata_2026-12-29.json` | 25 个组织、模型 id/createdAt/downloads/likes/tags；本报告用其核对 createdAt 与许可标签 |
| S112 | （无） | 中间扫描文件已清理，不作为交付 |

## 8. 来源质量评估与覆盖缺口

**强来源（已核实）**：

- 参数/上下文/许可：HF 模型卡 + `config.json` + HF API `safetensors.total`。
- 视觉 token 公式：`config.json` 的 `patch_size=16`、`spatial_merge_size=2`、`temporal_patch_size=2`。
- 量化体积：官方 GGUF 文件树（Q4_K_M/Q8_0/mmproj）。
- 许可：LICENSE 原文（Moondream/LFM/SAM/MinerU/Ultralytics）。
- 部署：llama.cpp/vLLM/RKLLM/OpenVINO/Ollama 官方文档。
- OCR 指标：PaddleOCR/GLM-OCR/MiniCPM-OCR/DeepSeek-OCR 模型卡与论文。

**中等来源（需注意）**：

- 厂商自报基准（Qwen/Gemma/MiniCPM/GLM/PaddleOCR 等）：未独立复现；不同版本/提示词会变化。
- Qwen3.8-27B 的完整视觉基准：卡内以图片/HTML 呈现，部分数字未提取。
- MiniCPM-V 4.7 的基准：以图片呈现，无法机读；只引用定性声明。
- Gemma 4 参数：卡内“effective/total”与 HF 权重总数有差异（如 E2B 5.1B vs 5.12B；26B-A4B 25.2B vs 25.81B）；以 HF 权重总数与官方文档并列。

**弱来源/未核实**：

- Qwen3.5 “2 小时视频”：无官方表述；本报告按 token 预算推算。
- InternVL 4：未找到公开权重。
- PaddleOCR-VL-1.8：仅搜索/文档提及，未核实模型卡。
- DeepSeek-OCR-2 91.09：第三方汇总，官方摘要只给 +3.73%。
- Qwen3.5 在 RKLLM 的视觉支持：README 列模型但示例为 Qwen3-VL。
- Surya 模型 OpenRAIL-M 的具体限制：未逐条阅读。
- MinerU 附加条件：未逐条阅读。

**覆盖缺口**：

- 未实测任何端侧设备（本报告为桌面调研，无 RK3588/Jetson/手机实测数据）。
- 未覆盖 Qualcomm QNN、MediaTek NeuroPilot、Apple Core ML 的具体转换命令。
- 未覆盖 SAM 3 的端侧量化/蒸馏方案。
- 未覆盖 YOLO26 的 INT8 校准与精度损失。
- 未覆盖视频模型（VideoLLaMA3 等）的最新 2026 版本；2026 年视频理解主要被 Qwen3.5/Qwen3-VL 吸收。
- 未覆盖 GUI Agent 的完整评测（ScreenSpot/OSWorld 仅引用模型卡数字）。
- 未覆盖中国法规的逐条合规映射；仅做工程提示。

---

> 备注：本文件中的 URL 均为 2026-12-29 访问；若后续链接失效，请以模型卡/仓库的最新版本为准。第三方链接仅作交叉参考，不作为关键数字的唯一依据。
