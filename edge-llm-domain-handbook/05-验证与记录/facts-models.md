# 事实核验表：开源模型与许可证（models）

> **基准日期**：2026-12-29
> **对应报告**：[`01-调研资料/01-模型全景与选型.md`](../01-调研资料/01-模型全景与选型.md)
> **来源索引**：[`06-来源存档/sources-models.md`](../06-来源存档/sources-models.md)
> **用途**：把报告中每个关键数字/结论拆成可复核的事实条目；本表只记录“读到原文/接口返回”的内容，估算与推断单独标注。

## 0. 核实方式缩写

| 缩写 | 含义 | URL 模板 |
|---|---|---|
| HFAPI(id) | Hugging Face API 模型元数据（safetensors.total、cardData.license/license_name、createdAt、pipeline_tag） | `https://huggingface.co/api/models/{id}` |
| HF(id) | HF 模型卡 README 原文 | `https://huggingface.co/{id}/raw/main/README.md` |
| CFG(id) | HF config.json 原文 | `https://huggingface.co/{id}/blob/main/config.json` |
| LIC(id) | HF LICENSE 原文 | `https://huggingface.co/{id}/blob/main/LICENSE` |
| SNAP | 元数据快照 `06-来源存档/hf_metadata_2026-12-29.json`（字段：id/createdAt/downloads/tags） | 本地文件 |
| PAPER | arXiv / HF Papers 原文 | 见来源索引 |
| BLOG | 机构官方博客 | 见来源索引 |
| CALC | 本报告工程估算（公式或人工判断） | 不适用 |
| 3P | 第三方平台/教程（仅作辅助） | 见来源索引 |

> 置信度：**高**=官方一手字段/原文直接读到；**中**=官方一手但口径需解释，或来自官方搜索索引/二手转述；**低**=估算/推断/未直接核实。

---

## A. Qwen 家族

| 编号 | 结论 / 数字 | 来源 | 核实方式 | 备注（置信度/口径） |
|---|---|---|---|---|
| A1 | Qwen3.5-4B：4,659,865,088 参数（4.66B）；Apache-2.0；image-text-to-text；HF 创建 2026-02-27 | HFAPI(Qwen/Qwen3.5-4B) | API 返回 `safetensors.total=4659865088`、`cardData.license=apache-2.0`、`createdAt=2026-02-27` | 高；参数含视觉编码器 |
| A2 | Qwen3.5-4B：32 层、hidden 2560、16 个 Q 头/4 个 KV 头、head_dim 256、词表 248,320、`max_position_embeddings=262144` | CFG(Qwen/Qwen3.5-4B) | 直接读 `text_config` | 高 |
| A3 | Qwen3.5-4B：原生 262,144，可扩展至 1,010,000；默认思考；工具调用用 `qwen3_coder` 解析；201 语言（厂商） | HF(Qwen/Qwen3.5-4B)；BLOG(qwen3.5) | README 原文 + 官方博客 | 高（201 语言为厂商自报） |
| A4 | Qwen3.5-0.8B：873,438,784 参数；24 层；hidden 1024；262,144 原生；卡面定位原型/微调/研究 | HFAPI/Qwen3.5-0.8B；HF(Qwen/Qwen3.5-0.8B) | API + README | 高 |
| A5 | Qwen3.5-2B：2,274,069,824 参数；262,144 原生；Apache-2.0 | HFAPI(Qwen/Qwen3.5-2B)；HF(Qwen/Qwen3.5-2B) | API + README | 高 |
| A6 | Qwen3.5-9B：9,653,104,368 参数；32 层；hidden 4096；262,144→1,010,000 | HFAPI(Qwen/Qwen3.5-9B)；HF(Qwen/Qwen3.5-9B) | API + README | 高 |
| A7 | Qwen3.5-27B：27,781,427,952 参数；64 层；262,144→1,010,000 | HFAPI(Qwen/Qwen3.5-27B)；HF(Qwen/Qwen3.5-27B) | API + README | 高 |
| A8 | Qwen3.5-35B-A3B：35,951,822,704 参数；35B 总/3B 激活；256 专家、8 路由+1 共享；262,144→1,010,000 | HFAPI(Qwen/Qwen3.5-35B-A3B)；HF(Qwen/Qwen3.5-35B-A3B) | API + README | 高；“3B 激活”为卡面口径 |
| A9 | Qwen3.5-122B-A10B：125,086,497,008 参数；262,144→1,010,000；Apache-2.0 | HFAPI(Qwen/Qwen3.5-122B-A10B)；HF(Qwen/Qwen3.5-122B-A10B) | API + README 的 Context Length | 高；激活 10B 来自命名，未在本次卡面逐字确认 |
| A10 | Qwen3.5-397B-A17B：403,397,928,944 参数；262,144→1,010,000；Apache-2.0 | HFAPI(Qwen/Qwen3.5-397B-A17B)；HF(Qwen/Qwen3.5-397B-A17B) | API + README | 高；激活 17B 来自命名 |
| A11 | Qwen3.5 Base 快照可见：0.8B/2B/4B/9B/35B-A3B；27B/122B Base 未在快照找到 | SNAP；HFAPI 查询 Qwen3.5-122B-A10B-Base 返回 401 | 快照过滤 + API 查询 | 中；“401”可能为 gated 或不存在，未进一步确认 |
| A12 | Qwen3.5-35B-A3B：Apache-2.0；HF 创建 2026-02-24 | HFAPI(Qwen/Qwen3.5-35B-A3B) | API | 高 |
| A13 | Qwen3.6-35B-A3B：35,951,822,704 参数；35B/3B；262,144→1,010,000；Apache-2.0；2026-04-15 | HFAPI/HF(Qwen/Qwen3.6-35B-A3B) | API + README | 高 |
| A14 | Qwen3.6-27B：27,781,427,952 参数；Apache-2.0；2026-04-21 | HFAPI(Qwen/Qwen3.6-27B) | API | 高 |
| A15 | Qwen3.8-27B：27,781,427,952 参数；262,144→1,000,000；Apache-2.0；2026-08-05；支持 `reasoning_effort`/`preserve_thinking` | HFAPI/HF(Qwen/Qwen3.8-27B) | API + README | 高 |
| A16 | Qwen3.8-Flash-Next：179,999,981,459（HF）；125B/6B 激活 +51B n-gram +4B MTP；512 专家、10 路由+1 共享；262,144→1,000,000 | HFAPI/HF(Qwen/Qwen3.8-Flash-Next) | API + README | 高；HF 计数含 n-gram/MTP |
| A17 | Qwen3.8-Flash-Next：`license=other`、`license_name=qwen-community-1.0`；2026-08-24 | HFAPI(Qwen/Qwen3.8-Flash-Next)；SNAP | API + 快照 | 高 |
| A18 | Qwen4-35B-A3B：56,823,261,843（HF）；35B/3B +20B n-gram +2B MTP；256 专家、8 路由+1 共享；1,048,576 ctx；Apache-2.0；2026-12-03 | HFAPI/HF/CFG(Qwen/Qwen4-35B-A3B) | API + README + config | 高 |
| A19 | Qwen3-VL-2B：2,127,532,032 参数；Apache-2.0；2025-10-19 | HFAPI(Qwen/Qwen3-VL-2B-Instruct) | API | 高 |
| A20 | Qwen3-VL-4B：4,437,815,808 参数；Apache-2.0；2025-10-11 | HFAPI(Qwen/Qwen3-VL-4B-Instruct) | API | 高 |
| A21 | Qwen3-VL-8B：8,767,123,696 参数；Apache-2.0；2025-10-11 | HFAPI(Qwen/Qwen3-VL-8B-Instruct) | API | 高 |
| A22 | Qwen3-VL-30B-A3B：31,070,754,032 参数；Apache-2.0；2025-09-30 | HFAPI(Qwen/Qwen3-VL-30B-A3B-Instruct) | API | 高 |
| A23 | Qwen3-VL-32B：33,357,390,064 参数；Apache-2.0；2025-10-19 | HFAPI(Qwen/Qwen3-VL-32B-Instruct) | API | 高 |
| A24 | Qwen3-VL-235B-A22B：235,670,022,896 参数；Apache-2.0；2025-09-22 | HFAPI(Qwen/Qwen3-VL-235B-A22B-Instruct) | API | 高 |
| A25 | Qwen3-VL：256K 原生、可扩 1M；Instruct/Thinking；视觉 Agent（操作 GUI/调用工具）；Apache-2.0 | HF(Qwen/Qwen3-VL-8B-Instruct) | README | 高（厂商能力描述） |
| A26 | Qwen2.5-VL-3B：3,754,622,976 参数；Qwen Research License（仅非商用，商用需申请） | HFAPI(Qwen/Qwen2.5-VL-3B-Instruct)；LIC(Qwen/Qwen2.5-VL-3B-Instruct) | API + LICENSE | 高 |
| A27 | Qwen2.5-VL-7B：8,292,166,656 参数；Apache-2.0；README 称当前 config 默认 32,768，可调高（如 64K） | HFAPI/HF(Qwen/Qwen2.5-VL-7B-Instruct) | API + README | 高 |
| A28 | Qwen2.5-VL-32B：33,452,718,336 参数；Apache-2.0；2025-03-21 | HFAPI(Qwen/Qwen2.5-VL-32B-Instruct) | API | 高 |
| A29 | Qwen2.5-VL-72B：73,410,777,344 参数；`license=other`、`license_name=qwen`；2025-01-27 | HFAPI(Qwen/Qwen2.5-VL-72B-Instruct) | API | 中；许可条款未读 |
| A30 | Qwen3-Omni-30B-A3B-Instruct：35,259,818,545（HF）；`license=other`、`license_name=apache-2.0`；2025-09-20；LICENSE 文件 404 | HFAPI(Qwen/Qwen3-Omni-30B-A3B-Instruct) | API + LICENSE 请求 | 中；按 Apache-2.0 倾向处理，建议确认 |
| A31 | Qwen3-Omni-30B-A3B-Thinking：31,719,205,488 参数；`other/apache-2.0`；2025-09-15 | HFAPI(Qwen/Qwen3-Omni-30B-A3B-Thinking) | API | 中 |
| A32 | Qwen2.5-Omni-7B：10,732,225,440（HF）；`other/apache-2.0`（LICENSE 为 Apache-2.0）；2025-03-22 | HFAPI(Qwen/Qwen2.5-Omni-7B) + LICENSE 复核 | API | 高 | 7B 为 Apache-2.0 |
| A33 | Qwen3-ASR-0.6B：938,008,576 参数；52 语言/方言；Apache-2.0；2026-01-28 | HFAPI/HF(Qwen/Qwen3-ASR-0.6B) | API + README | 高 |
| A34 | Qwen3-ASR-1.7B：2,349,217,408 参数；Apache-2.0；2026-01-28 | HFAPI(Qwen/Qwen3-ASR-1.7B) | API | 高 |
| A35 | Qwen3-TTS-12Hz-0.6B-Base：914,643,008 参数；10 语言、3 秒克隆、97ms（厂商）；Apache-2.0；2026-01-21 | HFAPI/HF(Qwen/Qwen3-TTS-12Hz-0.6B-Base) | API + README | 高（97ms 为厂商自报） |
| A36 | Qwen3-TTS-12Hz-1.7B-CustomVoice：1,916,676,352 参数；Apache-2.0；2026-01-21 | HFAPI(Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice) | API | 高 |
| A37 | llama.cpp 已合并 Qwen3.5 系列支持（PR #19468，2026-02-09） | GitHub PR #19468（搜索结果） | 搜索索引 | 中；PR 页面状态来自搜索摘要，未直接打开 |
| A38 | 快照中 Qwen3.5 无官方 GGUF 仓库 | SNAP | 过滤 `Qwen3.5.*GGUF` | 高（“未发现”不等于绝对不存在） |

---

## B. DeepSeek 家族

| 编号 | 结论 / 数字 | 来源 | 核实方式 | 备注（置信度/口径） |
|---|---|---|---|---|
| B1 | V4.1-Flash-1214：763,205,315,794 参数（HF）；MIT；image-text-to-text；1M ctx；HF 2026-12-12 | HFAPI/CFG(deepseek-ai/DeepSeek-V4.1-Flash-1214) | API + config | 高 |
| B2 | V4.1-Flash：552B 骨干；prefill 激活 8B、decode 激活 16B；1M ctx；45T 多模态 token 预训练；全局 KV 890 bytes/token | PAPER（arXiv:2609.19969） | 论文摘要 | 高（论文口径） |
| B3 | V4.1-Flash-1214 相对 1017 的改进：并行工具调用；Terminal-Bench 4.1 61.1 vs 39.2 等 | Cloudflare 变更日志 | 3P | 中；第三方平台转述，未独立复现 |
| B4 | V4.1-Flash-1214：$0.300/百万输入、$0.006/百万缓存输入、$1.200/百万输出；1017 于 2026-12-28 起别名到 1214 | Cloudflare 变更日志 | 3P | 中；平台价，随时间变化 |
| B5 | V4-Flash（preview）：284B 总/13B 激活；V4-Pro：1.6T 总/49B 激活；1M ctx | PAPER（arXiv:2606.19348） | 论文摘要 | 高 |
| B6 | V4-Flash-0731：304,180,418,494（HF）；MIT；2026-07-31；带 DSpark 投机解码模块 | HFAPI/HF(deepseek-ai/DeepSeek-V4-Flash-0731) | API + README | 高 |
| B7 | V4-Pro-0813：1,650,497,936,906（HF）；MIT；2026-08-13 | HFAPI(deepseek-ai/DeepSeek-V4-Pro-0813) | API | 高 |
| B8 | V4-Flash：290,944,616,402；V4-Pro：1,598,839,674,782；MIT；2026-04-22 | HFAPI(deepseek-ai/DeepSeek-V4-Flash, DeepSeek-V4-Pro) | API | 高 |
| B9 | V4.1-Flash-1017：763,205,315,794；MIT；2026-10-17 | HFAPI(deepseek-ai/DeepSeek-V4.1-Flash-1017) | API | 高 |
| B10 | DeepSeek-OCR-2：3,389,119,360 参数；Apache-2.0；2026-01-27；config：8192 ctx、12 层、hidden 1280 | HFAPI/CFG(deepseek-ai/DeepSeek-OCR-2) | API + config | 高 |
| B11 | DeepSeek-OCR：3,336,106,240 参数；MIT；2025-10-17 | HFAPI(deepseek-ai/DeepSeek-OCR) | API | 高 |
| B12 | R1 蒸馏系列参数：1.5B=1.78B、7B=7.62B、8B=8.03B、14B=14.77B、32B=32.76B、70B=70.55B；config 上下文 131,072 | HFAPI(deepseek-ai/DeepSeek-R1-Distill-*)；CFG(…Qwen-7B/Qwen-1.5B/Llama-8B) | API 批量查询 + config | 高 |
| B13 | R1-0528-Qwen3-8B：8,190,735,360 参数；MIT；2026-05-29；AIME 2024 86.0（厂商） | HFAPI/HF(deepseek-ai/DeepSeek-R1-0528-Qwen3-8B) | API + README | 高（分数为厂商自报） |
| B14 | DeepSeek-R1 系列（含 Base/Chat）支持商用与蒸馏；代码/权重 MIT | HF(deepseek-ai/DeepSeek-R1) | README“5. License” | 高 |
| B15 | R1 开源了 R1-Zero、R1 及六个基于 Llama 与 Qwen 的稠密蒸馏模型 | HF(deepseek-ai/DeepSeek-R1) | README | 高；具体底座版本见 R1 技术报告（本次未逐条核对） |
| B16 | V4.1-Flash 论文 552B 与 HF 763.2B 不一致 | PAPER + HFAPI | 交叉对比 | 待核实；差额可能来自视觉/MTP/嵌入，未拆解 |
| B17 | V4.1-Flash 在 HF 上的量化配置：FP8 权重 + FP4 experts | CFG(deepseek-ai/DeepSeek-V4.1-Flash-1214) | config `quantization_config` | 高 |

---

## C. 其他端侧模型

| 编号 | 结论 / 数字 | 来源 | 核实方式 | 备注（置信度/口径） |
|---|---|---|---|---|
| C1 | MiniCPM5-15B-A2.5B：15B/2.5B 激活；524,288 ctx；Apache-2.0；2026-11-18；GGUF/MLX/LiteRT/GPTQ/DSpark | HF(openbmb/MiniCPM5-15B-A2.5B) | README | 高（激活/上下文为卡面） |
| C2 | MiniCPM5-15B-A2.5B 为纯文本（text-generation），非视觉模型 | HFAPI(openbmb/MiniCPM5-15B-A2.5B) | `pipeline_tag=text-generation` | 高 |
| C3 | MiniCPM5-2B：2.52B（非嵌入 1.98B）；131,072 ctx；Apache-2.0；2026-09-06 | HF(openbmb/MiniCPM5-2B)；HFAPI | README + API | 高 |
| C4 | MiniCPM5-1B：1.08B；Apache-2.0；2026-05-21；text-generation | HFAPI(openbmb/MiniCPM5-1B) | API | 高 |
| C5 | MiniCPM-V-4.7-1B：1.55B（HF）；262,144 ctx；24 层、hidden 1024；Apache-2.0；2026-10-06 | HFAPI/CFG(openbmb/MiniCPM-V-4.7-1B) | API + config | 高 |
| C6 | MiniCPM-V-4.7-35B-A3B：35B/3B；Apache-2.0；2026-10-07 | SNAP + HF(openbmb/MiniCPM-V-4.7-35B-A3B) | 快照 + README | 中；未查 HF 参数计数 |
| C7 | MiniCPM-OCR-1.0：1.3B；Apache-2.0；2026-10-21；Real5-OmniDocBench 93.68（厂商） | HF(openbmb/MiniCPM-OCR-1.0) | README | 高（分数为厂商自报） |
| C8 | MiniCPM-o-4.5：9B；Apache-2.0；2026-02-03；SigLip2+Whisper-medium+CosyVoice2+Qwen3-8B；全双工 | HF(openbmb/MiniCPM-o-4_5) | README | 高 |
| C9 | LFM3-1.7B：1.73B；256K ctx；LFM Open License v1.0；2026-10-23；GGUF/MLX/ONNX/FP8/NVFP4 | HFAPI/HF(LiquidAI/LFM3-1.7B) | API + README | 高 |
| C10 | LFM3-VL-2B：1.92B；128K ctx；2026-10-19 | HFAPI/HF(LiquidAI/LFM3-VL-2B) | API + README | 高 |
| C11 | LFM3-Audio-2B：2.00B；32K ctx；2026-09-08 | HFAPI/HF(LiquidAI/LFM3-Audio-2B) | API + README | 高 |
| C12 | LFM3-Omni-2B：2.17B；32K ctx；非推理（不支持 enable_thinking）；2026-10-21 | HFAPI/HF(LiquidAI/LFM3-Omni-2B) | API + README | 高 |
| C13 | Gemma 4 E2B：5,123,178,051（HF）；2.3B 有效/5.1B 含嵌入；128K；Apache-2.0；2026-03-02 | HFAPI/HF(google/gemma-4-E2B-it) | API + README | 高 |
| C14 | Gemma 4 E4B：7,996,156,490（HF）；4.5B 有效/8B 含嵌入；128K；2026-03-02 | HFAPI/HF(google/gemma-4-E4B-it) | API + README | 高 |
| C15 | Gemma 4 12B：11.95B；256K；2026-05-23；12B Unified 支持音/视/图 | HF(google/gemma-4-12B-it)；SNAP | README + 快照 | 高 |
| C16 | Gemma 4 26B-A4B：25,805,936,206（HF）；约 4B 激活；256K；2026-03-11 | HFAPI/HF(google/gemma-4-26B-A4B-it) | API + README | 高 |
| C17 | Gemma 4 31B：31,273,088,876（HF）；256K；2026-03-11 | HFAPI(google/gemma-4-31B-it) | API | 高 |
| C18 | Gemma 4 许可证为 Apache-2.0（卡面 + Google Gemma 文档为 Apache 2.0 全文），不是 Gemma Terms | HF(google/gemma-4-E2B-it)；Gemma 4 许可页 | README + 官方文档 | 高；这是 2026 年最重要的许可变化之一 |
| C19 | Gemma 4 模态：E2B/E4B/12B 为文本+图像+音频；26B-A4B/31B 为文本+图像；输出文本 | HF(google/gemma-4-E2B-it, gemma-4-26B-A4B-it) | README 的 Supported Modalities 表 | 高；视频支持在“Extended Multimodalities”与表格间存在解释空间 |
| C20 | Gemma 4 官方 QAT 变体：qat-q4_0-gguf、qat-w4a16-ct、qat-mobile（E2B/E4B） | SNAP | 快照过滤 `gemma-4.*qat` | 高 |
| C21 | Granite 4.2 3B/8B/30B：稠密、128K→512K、思考/工具调用、Apache-2.0、发布 2026-08-25；30B HF=29,276,770,304 | HF(ibm-granite/granite-4.2-8b)；HFAPI(ibm-granite/granite-4.2-30b) | README + API | 高 |
| C22 | Granite Speech 5.0 2B：6 语言 ASR/AST、4,096 ctx、Apache-2.0、发布 2026-10-20；支持英→普通话 | HF(ibm-granite/granite-speech-5.0-2b) | README | 高 |
| C23 | Granite Speech 5.0 470M TurboCTC-NC：CC-BY-NC-SA-4.0（非商用） | SNAP | 快照 license 标签 | 高 |
| C24 | Aion-1.0-Instruct-2.3B：约 2.29B、32,768 ctx、MIT、2026-11-18、8 语言含中文、工具调用 | HF(microsoft/Aion-1.0-Instruct-2.3B)；HFAPI | README + API | 高 |
| C25 | VibeVoice-ASR：8.67B、60 分钟/64K、50+ 语言、MIT、2026-01-21 | HF(microsoft/VibeVoice-ASR)；HFAPI | README + API | 高 |
| C26 | VibeVoice-ASR-Streaming-1.5B：2,814,116,321（HF）；MIT；2026-09-02 | HFAPI(microsoft/VibeVoice-ASR-Streaming-1.5B) | API | 高 |
| C27 | Olmo-3-7B-Instruct：65,536 ctx；Apache-2.0；2025-11-19 | CFG(allenai/Olmo-3-7B-Instruct)；HFAPI | config + API | 高；32B 上下文未单独确认 |
| C28 | olmicro：275M/450M/810M/1.4B/2.7B Base；65,536 ctx；Apache-2.0；2026-11-15 | HF(allenai/olmicro-2.7b-base) | README | 高 |
| C29 | SmolLM3-3B：3B；64K 训练、128K YaRN；Apache-2.0；2025-07-08；双模式推理 | HF(HuggingFaceTB/SmolLM3-3B) | README | 高 |
| C30 | SmolVLM2-2.2B-Instruct：2,246,784,880（HF）；Apache-2.0；2025-02-08 | HFAPI(HuggingFaceTB/SmolVLM2-2.2B-Instruct) | API | 高 |
| C31 | Llama 3.2 1B：1,235,814,400；3B：3,212,749,824；128K ctx；Llama 3.2 Community License；2024-09-25 | HFAPI(meta-llama/Llama-3.2-1B-Instruct, -3B-Instruct)；Meta 博客 | API + BLOG | 高 |
| C32 | Llama 3.2 许可：700M MAU 门槛、Built with Llama、Notice、AUP、贸易合规、衍生模型命名以 Llama 开头 | Llama 3.2 LICENSE | LICENSE 原文 | 高 |
| C33 | Ministral 3 3B=3,849,090,048；8B=8,918,026,240；14B=13,945,031,680；256K；Apache-2.0；2025-10-31 | HFAPI(mistralai/Ministral-3-*)；HF | API + README | 高 |
| C34 | Kimi-VL-A3B：16,407,657,776（HF）；2.8B 激活；MIT；Instruct 2025-04-09、Thinking-2506 2025-06-21 | HFAPI(moonshotai/Kimi-VL-A3B-*)；Kimi-VL 技术报告 | API + PAPER | 中；2.8B 激活来自论文摘要；128K 上下文未直接核实 |
| C35 | Kimi-Audio-7B-Instruct：9,766,336,640（HF）；MIT（Qwen2.5 衍生部分 Apache-2.0）；2025-04-25 | HFAPI/HF(moonshotai/Kimi-Audio-7B-Instruct) | API + README | 高 |
| C36 | GLM-4.6V-Flash：10,292,777,472；128K；MIT；2025-12-07 | HFAPI/HF(zai-org/GLM-4.6V-Flash) | API + README | 高 |
| C37 | GLM-4.7-Flash：31,221,488,576；202,752 ctx；47 层、hidden 2048、top-4；MIT；2026-01-19 | HFAPI/CFG(zai-org/GLM-4.7-Flash) | API + config | 高；激活参数未确认 |
| C38 | GLM-OCR：0.9B；MIT（+PP-DocLayoutV3 Apache-2.0）；2026-01-30；vLLM/SGLang/Ollama | HF(zai-org/GLM-OCR) | README | 高 |
| C39 | GLM-ASR-Nano-2512：1.5B；MIT；2025-12-09；中文方言/低音量 | HF(zai-org/GLM-ASR-Nano-2512) | README | 高 |
| C40 | InternVL3.5-4B-HF：4,732,489,216；Apache-2.0；2025-08-29；SFT 32K；DvD | HFAPI/HF(OpenGVLab/InternVL3_5-4B-HF) | API + README | 高 |
| C41 | Nemotron 3.5 Bolt E2B：5B 总/2B 有效；64K；OpenMDW-1.1；2026-11-18；源自 Gemma 4 E2B | HFAPI/HF(nvidia/NVIDIA-Nemotron-3.5-Bolt-E2B-BF16) | API + README | 高 |
| C42 | Dory2.0-4B：4,116,202,816；256K；OpenMDW-1.1；2026-12-22；循环层（4 loops） | HFAPI/HF(nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16) | API + README | 高；框架支持未合入 |
| C43 | North-Micro-Vision-Instruct：2,484,847,856；Apache-2.0；2026-08-10；128K LM/8K 多模态；非推理、无工具调用 | HFAPI/HF(CohereLabs/North-Micro-Vision-Instruct) | API + README | 高 |
| C44 | WePocketModel1.0-2B：2,213,241,664；2.23B、BF16 约 4.47GB；Apache-2.0；2026-11-16 | HFAPI/HF(tencent/WePocketModel1.0-2B) | API + README | 高 |
| C45 | HunyuanOCR：1,119,925,744；Tencent Hunyuan Community License；2025-11-18 | HFAPI/HF(tencent/HunyuanOCR) | API + README | 高 |
| C46 | Hy-MT3-1.8B：1,791,080,448；102 语言；8K ctx；Apache-2.0；2026-11-24 | HFAPI/HF(tencent/Hy-MT3-1.8B) | API + README | 高 |
| C47 | Ling-mini-2.0：16,255,643,392（16.26B）/1.43B 激活；128K；MIT；2025-09-08 | HFAPI/HF(inclusionAI/Ling-mini-2.0) | API + README | 高 |
| C48 | Qwen2.5-Omni-3B 存在（快照）；**`license_name: qwen-research`，LICENSE 原文为 Qwen Research License Agreement（非商用）** | 快照 + 官方 README/LICENSE（2026-12-29 复核） | 快照 | 高 | 主笔更正：与 7B 的 Apache-2.0 不同 |
| C49 | Qwen3.5-2B 卡面“原型/任务微调/研究”定位 | HF(Qwen/Qwen3.5-2B) | README | 高 |
| C50 | Qwen3.5-0.8B/2B 无 1.01M 扩展说明（仅 4B 及以上写可扩展） | HF(Qwen3.5-0.8B, Qwen3.5-2B) | README | 高 |

---

## D. 许可证关键条款

| 编号 | 结论 | 来源 | 核实方式 | 备注 |
|---|---|---|---|---|
| D1 | Qwen Community License 1.0：>1 亿 MAU 或 >$20M 月收入须显著展示模型名；MaaS 或 AI Work Assistant 业务须另获授权 | LIC(Qwen/Qwen3.8-Flash-Next) | LICENSE 原文 | 高 |
| D2 | Qwen Research License：仅非商业；商用需申请；用输出训练其他模型须标 “Built with Qwen”/“Improved using Qwen” | LIC(Qwen/Qwen2.5-VL-3B-Instruct) | LICENSE 原文 | 高 |
| D3 | LFM Open License v1.0：年收入 ≥$10M 的商业使用不在授权范围；非营利研究豁免；有专利授权 | LIC(LiquidAI/LFM3-1.7B) | LICENSE 原文 | 高 |
| D4 | Hunyuan Community License：不适用于欧盟/英国/韩国；>1 亿 MAU 须申请；不得用输出改进其他 AI 模型 | LIC(tencent/HunyuanOCR) | LICENSE 原文 | 高 |
| D5 | OpenMDW-1.1：免费无限制使用/修改/分发；附协议与声明；专利/版权诉讼终止；不限制输出 | OpenMDW 1.1 页面 | 官方许可文本 | 高 |
| D6 | Gemma 4：Apache-2.0（Google Gemma 文档为 Apache 2.0 全文） | Gemma 4 许可页 | 官方文档 | 高 |
| D7 | Llama 3.2 Community License：700M MAU、Built with Llama、Notice、AUP、贸易合规、无商标许可 | Llama 3.2 LICENSE | LICENSE 原文 | 高 |
| D8 | Qwen2.5-VL-72B：`other/qwen`，不是 Apache-2.0；条款未读 | HFAPI(Qwen/Qwen2.5-VL-72B-Instruct) | API | 中 |
| D9 | Qwen3-Omni：`license=other` + `license_name=apache-2.0`；LICENSE 文件 404 | HFAPI(Qwen/Qwen3-Omni-30B-A3B-Instruct) | API | 中 |
| D10 | DeepSeek V4/V4.1、DeepSeek-OCR（初代）、R1 蒸馏：MIT；DeepSeek-OCR-2 为 Apache-2.0；R1 卡面明确支持商用与蒸馏 | HFAPI/HF(deepseek-ai/*) | API + README | 高 |
| D11 | MIT 许可证没有明示专利授权 | MIT 文本（通用） | 许可原文常识 | 高；工程提醒 |
| D12 | Apache-2.0 要求保留 NOTICE、标注修改、专利诉讼终止；无商标授权 | Apache-2.0 文本 | 许可原文 | 高 |

---

## E. 估算与推断（非事实，仅供一阶筛选）

| 编号 | 估算/推断 | 依据 | 备注 |
|---|---|---|---|
| E1 | Q4_K_M ≈ 0.55–0.65 GB/十亿参（本表取 0.6）；Q8 ≈ 1.05；BF16 ≈ 2.0 | 常见 GGUF 量化比例 | 低（估算）；不含 KV/视觉/运行时 |
| E2 | Qwen3.5-27B Q4 ≈ 16.5GB；社区 Q4_K_M 约 16.8GB | CALC + 社区仓库（3P） | 中；用于校验公式 |
| E3 | Qwen3.5-35B-A3B Q4 ≈ 21.5GB | CALC（35.95B×0.6） | 低；24GB 很紧 |
| E4 | Qwen4-35B-A3B Q4 ≈ 34.0GB | CALC（56.82B×0.6） | 低；24GB 不可行 |
| E5 | DeepSeek-V4.1-Flash Q4 ≈ 458GB；BF16 ≈ 1,526GB | CALC（763.21B） | 低；官方仓库为 FP8/FP4 |
| E6 | Gemma 4 E2B Q4 ≈ 3.1GB；E4B ≈ 4.8GB | CALC（5.12B/8.0B） | 低；QAT 优先 |
| E7 | 1 万条×3,000 输出 token 的教师合成成本约 $40–50/轮 | CALC，基于 Cloudflare $0.3/$1.2 每百万 token | 低；不含验证/重试/人工，价格会变 |
| E8 | 4GB→0.8B、8GB→2B/4B、16GB→9B/12B/15B-MoE、24GB→27B/35B-A3B、48GB→27B-Q8/Qwen4-Q4 | 由 E1–E6 推导 | 低；需真机实测 |
| E9 | “端侧可行”均为基于体积/官方声明的判断，未做 RK3588/Jetson/树莓派/NPU 实测 | CALC/人工判断 | 低；见报告“待核实” |

---

## F. 存疑与未核实（不得当作已核实事实引用）

| 编号 | 存疑项 | 现状 | 后续核实方式 |
|---|---|---|---|
| F1 | Qwen3.8-Flash-Next 架构/激活参数的官方技术报告 | 仅卡面（125B/6B + 51B n-gram + 4B MTP、512 专家） | 查 Qwen 官方博客/arXiv |
| F2 | Qwen4-35B-A3B 的 56.82B 精确构成 | 卡面 35B+20B+2B，HF 56.82B，差额未拆 | 读模型卡细节/技术报告 |
| F3 | DeepSeek-V4.1-Flash 552B vs 763.2B 差异 | 论文与 HF 计数不一致 | 读论文正文/问官方 |
| F4 | Qwen3-Omni 许可 | `license_name=apache-2.0`，但 LICENSE 404 | 查官方 GitHub/ModelScope |
| F5 | Qwen2.5-VL-72B 许可条款 | `other/qwen`，未读原文 | 打开 LICENSE |
| F6 | Qwen3.5 27B/122B Base 是否存在 | 快照无；122B Base API 401 | 查 Qwen 组织完整列表/申请访问 |
| F7 | Llama 3.2 1B/3B 的 128K 上下文 | 仅 Meta 博客；config 未读（gated） | 申请访问后读 config |
| F8 | Kimi-VL 128K 上下文 | 二手资料/摘要；README 本次未逐字确认 | 读 Kimi-VL 技术报告/README 全文 |
| F9 | GLM-4.7-Flash 激活参数 | 仅总参 31.2B、top-4 | 查技术报告/官方文档 |
| F10 | MiniCPM-V-4.7-35B、MiniCPM-o-4.5 上下文 | 卡面未给数字 | 抓 config/技术报告 |
| F11 | Gemma 4 26B-A4B/31B 的视频输入 | 表格只列文本+图像，文字称全系支持视频 | 实测/官方文档 |
| F12 | VibeVoice-ASR-BitNet 的实际骨干 | HF 计数 322.6M，与“7B 级 BitNet”直觉不符 | 读模型卡/技术报告 |
| F13 | Dory2.0-4B 的 vLLM/llama.cpp 支持 | 卡面称 PR 在审/未合入 | 观察主线合入 |
| F14 | InternVL3.5 的部署默认上下文 | 卡面称 SFT 32K；config 未读 | 读 config |
| F15 | Molmo3/SmolVLM2/North/WePocket 的上下文与视觉 token 细节 | 未逐项读 config | 逐项抓 config |
| F16 | 各模型在 RK3588/Jetson/树莓派/手机 NPU 的吞吐与内存 | 未实测 | 真机 benchmark |
| F17 | Qwen3.5 在 llama.cpp/Ollama 各版本的支持完整度 | 仅确认 PR 合并；版本覆盖未测 | 按目标版本冒烟测试 |
| F18 | 第三方价格/下载量/社区 GGUF 体积 | 时点数据 | 重新查询 |

---

## G. 统计

| 类别 | 条目数 | 说明 |
|---|---:|---|
| A. Qwen | 38 | 含参数、上下文、许可、日期、生态 |
| B. DeepSeek | 17 | 含论文口径、HF 计数、价格、许可 |
| C. 其他模型 | 50 | MiniCPM/LFM/Gemma/Granite/Microsoft/AllenAI/HF/Meta/Mistral/Kimi/GLM/InternVL/NVIDIA/Cohere/腾讯/Ling |
| D. 许可证条款 | 12 | 重点条款与“other”字段 |
| E. 估算/推断 | 9 | 非事实，需实测 |
| F. 存疑 | 18 | 不得当作已核实事实 |
| **合计** | **144** | 其中 A–D 共 117 条为可复核事实/条款 |

> 复核建议：优先打开 A/B/C 中“中”置信度条目对应的 README/config；F 类在对外发布前应逐项关闭或保留“待核实”标记。
