# 视觉/视频/OCR 事实核验记录（facts-vision）

> 对应报告：`01-调研资料/07-视觉与视频理解.md`
> 基准日期：2026-12-29
> 方法：优先官方模型卡/官方文档/GitHub/论文；HF API 的 `safetensors.total` 作为参数量旁证；对厂商自报基准标注“官方自报”；对工程估算标注“估算”并给出公式。
> 说明：本文件只记录“可追溯的事实/计算”，不替代主报告的分析。

## 1. 模型参数、上下文、许可（官方）

| # | 断言 | 核实值 | 来源 | 类型 | 状态 |
|---:|---|---|---|---|---|
| 1 | Qwen3.5-4B 参数/上下文 | 4.66B；262,144 原生，可扩 1,010,000；Apache-2.0 | [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B)、[config](https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/config.json) | 官方 | 已核实 |
| 2 | Qwen3.5-0.8B 参数/上下文 | 0.87B；262,144；Apache-2.0 | [Qwen3.5-0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B) | 官方 | 已核实 |
| 3 | Qwen3.5-2B 参数/上下文 | 2.27B；262,144；Apache-2.0 | [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) | 官方 | 已核实 |
| 4 | Qwen3.5-9B 参数/上下文 | 9.65B；262,144，可扩 1,010,000；Apache-2.0 | [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) | 官方 | 已核实 |
| 5 | Qwen3.5-27B 参数/上下文 | 27.78B；262,144，可扩 1,010,000；Apache-2.0 | [Qwen3.5-27B](https://huggingface.co/Qwen/Qwen3.5-27B) | 官方 | 已核实 |
| 6 | Qwen3.5-35B-A3B 参数/上下文 | 35.95B；262,144；Apache-2.0 | [Qwen3.5-35B-A3B](https://huggingface.co/Qwen/Qwen3.5-35B-A3B) | 官方 | 已核实 |
| 7 | Qwen3.5 原生多模态 | `pipeline_tag: image-text-to-text`；“Causal Language Model with Vision Encoder”；支持 `image_url`/`video_url` | 同上 | 官方 | 已核实 |
| 8 | Qwen3.6-27B | 27.78B；262,144；图/视频；Apache-2.0 | [Qwen3.6-27B](https://huggingface.co/Qwen/Qwen3.6-27B) | 官方 | 已核实 |
| 9 | Qwen3.8-27B | 27.78B；262,144，可扩 1,000,000；图/视频；Apache-2.0 | [Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) | 官方 | 已核实 |
| 10 | Qwen4-35B-A3B | 35B-A3B + 20B n-gram + 2B MTP；1,048,576；图/视频；Apache-2.0；HF 权重 56.82B | [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)、[config](https://huggingface.co/Qwen/Qwen4-35B-A3B/raw/main/config.json) | 官方 | 已核实 |
| 11 | Qwen3-VL-2B/4B/8B/30B-A3B/32B/235B-A22B | 2.13B/4.44B/8.77B/31.07B/33.36B/235B；256K；Apache-2.0；Instruct/Thinking | [Qwen3-VL-4B](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct) 等 | 官方 | 已核实 |
| 12 | Qwen3-VL 特性 | 256K 可扩 1M；32 语言 OCR；GUI Agent；2D/3D grounding；DeepStack；时间戳对齐 | [Qwen3-VL GitHub](https://github.com/QwenLM/Qwen3-VL) | 官方 | 已核实 |
| 13 | Qwen2.5-VL-3B | 3B；128K；**qwen-research** 许可；MMMU 53.1；DocVQA 93.9 | [Qwen2.5-VL-3B](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct) | 官方 | 已核实 |
| 14 | Qwen2.5-VL-7B | 8.29B；128K；Apache-2.0 | [Qwen2.5-VL-7B](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct) | 官方 | 已核实 |
| 15 | Qwen3-Omni-30B-A3B | 35.26B 总；any-to-any；119 文本语言/19 语音输入/10 语音输出；`license: other` + `license_name: apache-2.0` | [Qwen3-Omni](https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Instruct) | 官方 | 已核实（许可需看 LICENSE） |
| 16 | DeepSeek-OCR | 3.34B；MIT；8K 上下文；DeepSeek3B-MoE-A570M + DeepEncoder | [DeepSeek-OCR](https://huggingface.co/deepseek-ai/DeepSeek-OCR) | 官方 | 已核实 |
| 17 | DeepSeek-OCR-2 | 3.39B；Apache-2.0；8K 上下文；DeepEncoder V2 | [DeepSeek-OCR-2](https://huggingface.co/deepseek-ai/DeepSeek-OCR-2) | 官方 | 已核实 |
| 18 | MiniCPM-V-4.7-1B | 1.55B；Apache-2.0；图/视频；4×/16× token 压缩；128 帧 | [MiniCPM-V-4.7-1B](https://huggingface.co/openbmb/MiniCPM-V-4.7-1B) | 官方 | 已核实 |
| 19 | MiniCPM-V-4.7-35B-A3B | 35.21B；Apache-2.0；MoE；官方称 iPhone 17 Pro Max 13+ token/s、3GB 内存 | [MiniCPM-V-4.7-35B-A3B](https://huggingface.co/openbmb/MiniCPM-V-4.7-35B-A3B) | 官方自报 | 已核实（性能需实测） |
| 20 | MiniCPM-OCR-1.0 | 1.30B；Apache-2.0；262K 上下文；Real5-OmniDocBench 93.68；OCRBench v2 54.7 | [MiniCPM-OCR-1.0](https://huggingface.co/openbmb/MiniCPM-OCR-1.0) | 官方自报 | 已核实 |
| 21 | LFM3-VL-2B | 1.92B（1.73B LM + 164M 视觉 + 25M projector）；128K；视频 2fps/4–768 帧；LFM Open License v1.0 | [LFM3-VL-2B](https://huggingface.co/LiquidAI/LFM3-VL-2B) | 官方 | 已核实 |
| 22 | LFM3-Omni-2B | 2.17B；文本/图/视频（含音轨）/16kHz 音频；文本或语音输出 | [LFM3-Omni-2B](https://huggingface.co/LiquidAI/LFM3-Omni-2B) | 官方 | 已核实 |
| 23 | LFM 许可限制 | 年营收 ≥1000 万美元的商业使用需另行授权 | [LICENSE](https://huggingface.co/LiquidAI/LFM3-VL-2B/blob/main/LICENSE) | 官方许可 | 已核实 |
| 24 | Gemma 4 E2B/E4B/12B/26B-A4B/31B | 5.12B/8.00B/11.96B/25.81B/31.27B（HF 权重）；128K/128K/256K/256K/256K | [E2B](https://huggingface.co/google/gemma-4-E2B-it)、[docs](https://ai.google.dev/gemma/docs/gemma-4) | 官方 | 已核实 |
| 25 | Gemma 4 模态 | E2B/E4B/12B 支持音频；26B-A4B/31B 不支持音频；12B 为 encoder-free | [docs](https://ai.google.dev/gemma/docs/gemma-4)、[E2B 卡](https://huggingface.co/google/gemma-4-E2B-it) | 官方 | 已核实 |
| 26 | Gemma 4 内存 | Q4：E2B 2.9GB、E4B 4.5GB、12B 6.7GB、26B-A4B 14.4GB、31B 17.5GB | [docs](https://ai.google.dev/gemma/docs/gemma-4) | 官方 | 已核实 |
| 27 | Gemma 3n | E2B 有效约 1.91B；32K；MobileNet-V5；PLE/MatFormer/条件加载；音频输入 | [docs](https://ai.google.dev/gemma/docs/gemma-3n) | 官方 | 已核实 |
| 28 | InternVL3.5 | 1B/2B/4B/8B/14B/30B-A3B/38B/241B-A28B + Flash；Apache-2.0；1024→256 token，Flash→64 | [InternVL3_5-4B](https://huggingface.co/OpenGVLab/InternVL3_5-4B)、[Flash](https://huggingface.co/OpenGVLab/InternVL3_5-4B-Flash) | 官方 | 已核实 |
| 29 | InternVL 4 | 截至 2026-12-29 未在 OpenGVLab HF 找到 InternVL4 | HF API 查询 | 第三方观察 | 待核实 |
| 30 | Molmo3-4B/8B | 4.88B/8.70B；Apache-2.0；Qwen3-4B/8B + SigLIP2 so400m/14-384；2D/3D grounding | [Molmo3-4B](https://huggingface.co/allenai/Molmo3-4B)、[8B](https://huggingface.co/allenai/Molmo3-8B) | 官方 | 已核实 |
| 31 | SmolVLM2-2.2B | 2.25B；Apache-2.0；视频推理约 5.2GB GPU RAM；MMMU 42；OCRBench 72.9 | [SmolVLM2](https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct) | 官方 | 已核实 |
| 32 | GLM-4.6V-Flash | 10.29B；MIT；128K；图/视频；Function Calling | [GLM-4.6V-Flash](https://huggingface.co/zai-org/GLM-4.6V-Flash) | 官方 | 已核实 |
| 33 | GLM-OCR | 1.33B；MIT；131K；OmniDocBench v1.5 94.62 | [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR) | 官方自报 | 已核实 |
| 34 | Granite Vision 5.0 4B | 4.00B；Apache-2.0；131K 上下文；granite-4.1-3b + SigLIP2 so400m/16-384；2026-11-30 发布 | [Granite Vision 5.0](https://huggingface.co/ibm-granite/granite-vision-5.0-4b) | 官方 | 已核实 |
| 35 | Granite Docling v2 2B | 2B；Apache-2.0；131K 上下文；95.8% content 1−NED（20,502 页/10 基准） | [Granite Docling v2](https://huggingface.co/ibm-granite/granite-docling-v2-2b) | 官方自报 | 已核实 |
| 36 | PaddleOCR-VL-1.6 | 0.959B；Apache-2.0；131K 上下文；OmniDocBench v1.6 96.33%；印章/定位/古文档 | [PaddleOCR-VL-1.6](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6) | 官方自报 | 已核实 |
| 37 | PaddleOCR-VL 语言 | 109 种语言 | [PaddleOCR-VL](https://huggingface.co/PaddlePaddle/PaddleOCR-VL) | 官方 | 已核实 |
| 38 | dots.ocr | 3.04B；MIT；1.7B LLM；100 语言；dots.ocr-bench 0.177；表格 TEDS 79.2 | [dots.ocr](https://huggingface.co/rednote-hilab/dots.ocr) | 官方自报 | 已核实 |
| 39 | Moondream 3 (Preview) | 9.27B（2B 激活）；32K；BSL 1.1 | [Moondream 3](https://huggingface.co/moondream/moondream3-preview)、[LICENSE](https://huggingface.co/moondream/moondream3-preview/blob/main/LICENSE.md) | 官方 | 已核实 |
| 40 | Phi-4-multimodal | 5.57B；MIT；128K；视觉仅英文；音频多语言 | [Phi-4-multimodal](https://huggingface.co/microsoft/Phi-4-multimodal-instruct) | 官方 | 已核实 |
| 41 | Kimi-VL-A3B-Thinking-2506 | 16.4B；MIT；128K；MMMU 64.0；OCRBench 869；VideoMMMU 65.2 | [Kimi-VL](https://huggingface.co/moonshotai/Kimi-VL-A3B-Thinking-2506) | 官方自报 | 已核实 |
| 42 | Mistral Small 4 | 119.4B（6.5B 激活）；256K；Apache-2.0；图/文 | [Mistral Small 4](https://huggingface.co/mistralai/Mistral-Small-4-119B-2603) | 官方 | 已核实 |
| 43 | VideoLLaMA3 | 2B/7B；Apache-2.0；图/视频 | [VideoLLaMA3](https://github.com/DAMO-NLP-SG/VideoLLaMA3) | 官方 | 已核实 |

## 2. 基准分数（官方自报）

| # | 模型 | 基准 | 数值 | 来源 | 备注 |
|---:|---|---|---|---|---|
| 44 | Qwen3.5-0.8B | MMMU / OCRBench / Video-MME / OmniDocBench | 49.0/47.4；74.5/79.1；63.8；61.0/70.6 | [Qwen3.5-0.8B](https://huggingface.co/Qwen/Qwen3.5-0.8B) | 斜杠为 thinking/非 thinking 或两种设置 |
| 45 | Qwen3.5-2B | MMMU / OCRBench / Video-MME / OmniDocBench | 64.2；84.5/85.4；75.6；79.8/80.9 | [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) | 官方对照表 |
| 46 | Qwen3.5-4B | MMMU / OCRBench / Video-MME / OmniDocBench / ScreenSpot Pro | 77.6；85.0；83.5；86.2；60.3 | [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) | 官方对照表 |
| 47 | Qwen3.5-9B | MMMU / OCRBench / Video-MME / OmniDocBench / ScreenSpot Pro | 78.4；89.2；84.5；87.7；65.2 | [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) | 官方对照表 |
| 48 | Qwen3.5-27B | MMMU / OCRBench / Video-MME / OmniDocBench / ScreenSpot Pro | 82.3；89.4；87.0；88.9；70.3 | [Qwen3.5-27B](https://huggingface.co/Qwen/Qwen3.5-27B) | 官方对照表 |
| 49 | Qwen3.5-35B-A3B | MMMU / OCRBench / Video-MME | 81.4；91.0；86.6 | [Qwen3.5-27B 对照表](https://huggingface.co/Qwen/Qwen3.5-27B) | 官方对照表 |
| 50 | Qwen3.5-122B-A10B | MMMU / OCRBench / Video-MME | 83.9；92.1；87.3 | 同上 | 官方对照表 |
| 51 | Qwen3.6-27B | MMMU / OCRBench / Video-MME / MMBench / RealWorldQA | 82.9；89.4；87.7；92.3；84.1 | [Qwen3.6-27B](https://huggingface.co/Qwen/Qwen3.6-27B) | 官方对照表 |
| 52 | Qwen3.8-27B | OmniDocBench 1.5 / RealWorldQA | 91.1；85.9 | [Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) | 其他视觉分数为图片，未提取 |
| 53 | Qwen3-VL-2B | MMMU / OCRBench | 61.4；79.2 | [Qwen3.5-0.8B 对照表](https://huggingface.co/Qwen/Qwen3.5-0.8B) | 官方对照表 |
| 54 | Qwen3-VL-4B | MMMU / OCRBench | 70.8；80.8 | 同上 | 官方对照表 |
| 55 | Qwen3-VL-30B-A3B | MMMU / OCRBench / Video-MME / OmniDocBench / ScreenSpot Pro | 76.0；83.9；79.9；86.8；60.5 | [Qwen3.5-4B 对照表](https://huggingface.co/Qwen/Qwen3.5-4B) | 官方对照表 |
| 56 | Qwen3-VL-235B-A22B | MMMU / OCRBench / Video-MME | 80.6；87.5；83.8 | [Qwen3.5-27B 对照表](https://huggingface.co/Qwen/Qwen3.5-27B) | 官方对照表 |
| 57 | Gemma 4 E2B/E4B/12B/26B-A4B/31B | MMMU-Pro | 44.2/52.6/69.1/73.8/76.9 | [Gemma 4 E2B](https://huggingface.co/google/gemma-4-E2B-it) | 官方 |
| 58 | Gemma 4 E2B/E4B/12B/26B-A4B/31B | OmniDocBench 1.5（编辑距离↓） | 0.290/0.181/0.164/0.149/0.131 | 同上 | 官方 |
| 59 | Kimi-VL-A3B-Thinking-2506 | MMMU / OCRBench / VideoMMMU / MathVista | 64.0；869；65.2；80.1 | [Kimi-VL](https://huggingface.co/moonshotai/Kimi-VL-A3B-Thinking-2506) | 官方 |
| 60 | SmolVLM2-2.2B | MMMU / OCRBench / ChartQA | 42；72.9；68.84 | [SmolVLM2](https://huggingface.co/HuggingFaceTB/SmolVLM2-2.2B-Instruct) | 官方 |
| 61 | Qwen2.5-VL-3B | MMMU / DocVQA / TextVQA / MMBench | 53.1；93.9；79.3；77.6 | [Qwen2.5-VL-3B](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct) | 官方 |
| 62 | DeepSeek-OCR-2 | OmniDocBench v1.5 | 91.09（第三方汇总）；较 DeepSeek-OCR +3.73% | [Abaka 汇总](https://www.abaka.ai/blog/deepseek-ocr2-omnidocbench-v15)、[论文](https://arxiv.org/abs/2601.20552) | 第三方/论文；91.09 未在官方摘要直接给出 |
| 63 | DeepSeek-OCR | 压缩比 <10× 时 OCR 精度 | 97%；20× 约 60% | [arXiv:2510.18234](https://arxiv.org/abs/2510.18234) | 官方论文 |
| 64 | DeepSeek-OCR | 视觉 token | 100 token 超 GOT-OCR2.0；<800 token 超 MinerU2.0；A100-40G 日产 20 万+ 页 | 同上 | 官方论文 |
| 65 | PaddleOCR-VL-1.6 | OmniDocBench v1.6 | 96.33% | [PaddleOCR-VL-1.6](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6) | 官方自报 |
| 66 | GLM-OCR | OmniDocBench v1.5 | 94.62 | [GLM-OCR](https://huggingface.co/zai-org/GLM-OCR) | 官方自报 |
| 67 | MiniCPM-OCR-1.0 | Real5-OmniDocBench / OCRBench v2 | 93.68 / 54.7 | [MiniCPM-OCR-1.0](https://huggingface.co/openbmb/MiniCPM-OCR-1.0) | 官方自报 |
| 68 | Surya | OmniParseBench / olmOCR-bench | 85.9 / 83.7% | [Surya GitHub](https://github.com/datalab-to/surya) | 官方自报 |
| 69 | MinerU | OmniDocBench 1.6 | Standard 95.71；Basic 93.07 | [MinerU GitHub](https://github.com/opendatalab/MinerU) | 官方自报 |
| 70 | PP-OCRv6 | 相对 PP-OCRv5_server | 检测 +4.6%、识别 +5.1%；CPU 端到端 5.2×；34.5M | [PaddleOCR GitHub](https://github.com/PaddlePaddle/PaddleOCR) | 官方自报 |
| 71 | YOLO26n | COCO mAP / 延迟 | 40.9 mAP；CPU ONNX 5.49ms；T4 TensorRT 0.447ms；2.4M 参数 | [Ultralytics GitHub](https://github.com/ultralytics/ultralytics) | 官方数据 |
| 72 | RF-DETR 许可 | 检测/分割 | Nano/Small/Medium/Large 与 Seg 为 Apache-2.0；Atto/Femto/Pico/XL/2XL 为 PML 1.0 | [RF-DETR GitHub](https://github.com/roboflow/rf-detr) | 官方 |
| 73 | SAM 3 | 概念/版本 | 400 万+ 概念；SAM 3.1（2026-03-27） | [SAM 3 GitHub](https://github.com/facebookresearch/sam3) | 官方 |
| 74 | MinerU 许可 | 许可类型 | MinerU Open Source License（基于 Apache 2.0 + 附加条件） | [MinerU GitHub](https://github.com/opendatalab/MinerU) | 官方 |
| 75 | Surya 许可 | 代码/模型 | 代码 Apache-2.0；模型 OpenRAIL-M | [Surya GitHub](https://github.com/datalab-to/surya) | 官方 |

## 3. 部署/工具链事实

| # | 断言 | 核实值 | 来源 | 类型 |
|---:|---|---|---|---|
| 76 | llama.cpp 多模态 | `libmtmd`；image/audio/video；`--mmproj`、`--no-mmproj`、`--no-mmproj-offload` | [llama.cpp docs](https://github.com/ggml-org/llama.cpp/blob/master/docs/multimodal.md) | 官方 |
| 77 | llama.cpp Qwen3-VL 视频 prompt | PR #31619（2026-12-16 关闭） | [PR](https://github.com/ggml-org/llama.cpp/pull/31619) | 官方仓库 |
| 78 | llama.cpp Qwen3.5 缓存复用 | IMROPE 模型缓存复用被禁用，后续追问全量重 prefill | [issue #32316](https://github.com/ggml-org/llama.cpp/issues/32316) | 官方仓库 issue |
| 79 | llama.cpp Qwen3-VL 视觉 embedding | 约 5× HF 精度底噪，可能精度下降 | [issue #29251](https://github.com/ggml-org/llama.cpp/issues/29251) | 官方仓库 issue |
| 80 | llama.cpp CUDA FA | Qwen3.5/Qwen3-VL 在 `-fa` 下图像 embedding 可能错误 | [issue #29629](https://github.com/ggml-org/llama.cpp/issues/29629) | 官方仓库 issue |
| 81 | vLLM Qwen3.5 | 有 recipe；支持 `--mm-encoder-tp-mode data`、`--mm-processor-cache-type shm` | [vLLM recipe](https://docs.vllm.ai/projects/recipes/en/latest/Qwen/Qwen3.5.html) | 官方 |
| 82 | vLLM Qwen3-VL | 有 recipe；`--limit-mm-per-prompt.video`、`--async-scheduling` | [vLLM recipe](https://docs.vllm.ai/projects/recipes/en/latest/Qwen/Qwen3-VL.html) | 官方 |
| 83 | RKLLM 平台/模型 | RK3588/RK3576/RK3562；Qwen2/2.5/3/3.5、Qwen2-VL/Qwen3-VL、MiniCPM-V-2.6、DeepSeek-OCR、InternVL2/3-1B、SmolVLM | [RKLLM](https://github.com/airockchip/rknn-llm) | 官方 |
| 84 | RKLLM 版本兼容 | Runtime v2.0.0 不能加载 v1.x 的 `.rkllm` | 同上 | 官方 |
| 85 | OpenVINO GenAI VLM | `VLMPipeline`，支持 images/videos/audios，CPU/GPU/NPU | [OpenVINO docs](https://openvinotoolkit.github.io/openvino.genai/docs/use-cases/visual-processing/) | 官方 |
| 86 | Ollama qwen3.5 | vision/tools/thinking；0.8b–122b | [Ollama](https://ollama.com/library/qwen3.5) | 官方 |
| 87 | Qwen3.5-4B GGUF 体积 | Q4_K_M 2.89GB；Q8 4.27GB；BF16 8.03GB；mmproj Q8 350MB；BF16 644MB | [ggml-org](https://huggingface.co/ggml-org/Qwen3.5-4B-GGUF) | 官方仓库 |
| 88 | Qwen3.5-2B/9B/27B GGUF 体积 | Q4_K_M 1.22GB/5.42GB/15.97GB；mmproj BF16 640MB/879MB/888MB | [unsloth](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF) | 第三方转换 |
| 89 | Qwen3-VL-2B/4B/8B GGUF 体积 | Q4_K_M 1.06GB/2.38GB/4.79GB；mmproj Q8 424MB/433MB/717MB | [2B](https://huggingface.co/Qwen/Qwen3-VL-2B-Instruct-GGUF)、[4B](https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct-GGUF)、[8B](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF) | 官方仓库 |
| 90 | MiniCPM-V-4.7-1B GGUF | Q4_K_M 641MB；mmproj f16 1.06GB；4x mmproj 859MB | [GGUF](https://huggingface.co/openbmb/MiniCPM-V-4.7-1B-gguf) | 官方仓库 |
| 91 | MiniCPM-OCR-1.0 GGUF | Q4_K_M 505MB；mmproj f16 859MB | [GGUF](https://huggingface.co/openbmb/MiniCPM-OCR-1.0-gguf) | 官方仓库 |
| 92 | LFM3-VL-2B GGUF | Q4_K_M 1.05GB；mmproj Q8 194MB | [GGUF](https://huggingface.co/LiquidAI/LFM3-VL-2B-GGUF) | 官方仓库 |

## 4. 派生估算（需实测）

| # | 估算项 | 公式/假设 | 结果 | 说明 |
|---:|---|---|---|---|
| 93 | Qwen 视觉 token | `ceil(H/32)×ceil(W/32)`（patch 16 + merge 2） | 224²→49；448²→196；1024²→1024；1080p→2040；4K→8160；A4 300dpi→8580；4096²→16384 | 由 config.json 的 patch/merge 推得 |
| 94 | 视频 token | `ceil(F/2)×ceil(H/32)×ceil(W/32)`（temporal patch 2） | 448²→98 token/帧；256²→32；1024²→512 | 同上 |
| 95 | 224k 视频预算 | `224000/(token/帧×fps)` | 448²/2fps≈19 分钟；256²/1fps≈120 分钟；1024²/2fps≈3.7 分钟 | 估算 |
| 96 | Qwen3.5-4B KV | 8 全注意力层 × 4 KV × 256 × 2(K,V) × 2B | 32KiB/token；32K≈1GiB；128K≈4GiB | 按 config.json；未计开销 |
| 97 | Qwen3-VL-4B KV | 36 层 × 8 KV × 128 × 2 × 2B | 144KiB/token；32K≈4.5GiB；128K≈18GiB | 同上 |
| 98 | Qwen3.5-4B prefill | 2×4.34B×1124 + 2×0.32B×4096（LLM 约 4.34B，视觉塔约 0.32B） | 约 9.8 + 2.6 = 12.4 TFLOPs；3 TOPS 下约 4.1s | 假设 30% 利用率；需实测 |
| 99 | Qwen3.5-4B decode | 3.2GB 权重 / 有效带宽 | 20GB/s→上限 6.2 tok/s；50GB/s→15.6 tok/s | 估算，未计 KV/采样 |
| 100 | Qwen4-35B-A3B 1M KV | 10 全注意力层 × 4 KV × 256 × 2 × 2B × 1M | 约 40GiB | 说明 1M 上下文非端侧可行 |

## 5. 复现与核对命令

```bash
# 查看模型参数量与许可（HF API）
curl -s https://huggingface.co/api/models/Qwen/Qwen3.5-4B | jq '.safetensors.total, .tags'

# 查看 Qwen3.5 视觉配置
curl -s https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/config.json | jq '.vision_config, .text_config.max_position_embeddings'

# 查看 Qwen3-VL 的层数/KV heads/上下文
curl -s https://huggingface.co/Qwen/Qwen3-VL-4B-Instruct/raw/main/config.json | jq '.text_config | {num_hidden_layers,num_key_value_heads,head_dim,max_position_embeddings}'

# 查看 GGUF 文件体积
curl -s "https://huggingface.co/api/models/ggml-org/Qwen3.5-4B-GGUF/tree/main" | jq '.[] | select(.path|test("Q4_K_M|mmproj")) | {path,size}'
```

## 6. 未核实/需主笔补充

1. **Qwen3.5 “2 小时视频”**：官方模型卡无此表述；仅“hour-scale videos”（Qwen3.8 卡）与 224k video token 配置（Qwen3.5 系列卡）。按 token 计算，2 小时需 256²/1fps 级别采样。**建议不要写成原生支持 2 小时**。
2. **InternVL 4**：未在 OpenGVLab HF 找到；最新公开为 InternVL3.5/3.5-Flash（2025-08/09）。
3. **PaddleOCR-VL-1.8**：官方文档/搜索称 2026-12-03 发布，但本报告主要核实 1.6 卡；1.8 的指标/端侧支持待补。
4. **Qwen3.8-27B 完整视觉基准**：MMMU/OCRBench 等未从 HTML 表格中提取到；仅 OmniDocBench 1.5 91.1、RealWorldQA 85.9。
5. **Qwen4-35B-A3B 视觉基准**：卡内未列；需实测或等官方补充。
6. **Qwen3.5 在 RKLLM 的视觉分支**：README 列出 Qwen3.5，但视觉示例是 Qwen3-VL/Qwen2.5-VL；需实测。
7. **Gemma 4 许可**：HF 标 Apache-2.0，官方另有 Gemma 4 license/Terms；商用需逐条核对。
8. **Qwen3-Omni 许可**：`license: other` + `license_name: apache-2.0`；以 LICENSE 文件为准。
9. **Surya 模型许可**：OpenRAIL-M 的具体限制需读模型卡。
10. **MinerU 附加条件**：需读 LICENSE.md。
11. **基准分数**：均为厂商自报（除注明第三方）；不同版本/提示词/解码参数会变化，不可直接横向比较。
12. **KV/token/prefill/decode**：均为按 config.json 的工程估算，需在目标设备实测。
13. **YOLO27**：搜索结果显示仓库描述出现“YOLO27”字样，但 README 主推 YOLO26；截至 2026-12-29 未见稳定发布。
