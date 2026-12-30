# 事实核验表：端侧语音输入输出与音频大模型（facts-audio）

> 配套报告：[06-语音输入输出.md](E:/AI_WORK/AI_DEV_LLM/edge-llm-domain-handbook/01-调研资料/06-语音输入输出.md)
> 来源存档：[sources-audio.md](E:/AI_WORK/AI_DEV_LLM/edge-llm-domain-handbook/06-来源存档/sources-audio.md)
> 核验日期：**2026-12-29**（Asia/Shanghai）
> 证据等级：**A=一级官方原文**；**B=二级/第三方对比**；**C=本文估算/推算**；**D=待核实/冲突**
> 口径：基准数字均带数据集与条件；"≈"表示估算；不同来源的同名指标不可直接比较。

---

## 1. Qwen3-ASR / ForcedAligner

| # | 事实 | 结论/数值 | 来源 | 等级 | 条件/备注 |
|---|---|---|---|---|---|
| A1 | Qwen3-ASR 开源日期 | 2026-01-29（GitHub News）；HF 仓库 2026-01-28；博客 2026-01-30 | Qwen3-ASR README / 阿里云博客 / HF 快照 | A | 三个日期分别对应代码发布、权重上传、博客 |
| A2 | 开源模型 | Qwen3-ASR-0.6B、Qwen3-ASR-1.7B、Qwen3-ForcedAligner-0.6B | 官方 | A | — |
| A3 | 原生 Transformers 支持 | 2026-06-26（含 torch.compile） | Qwen3-ASR README | A | 之前需 qwen-asr 包 |
| A4 | 语言覆盖 | 30 种语言 + 22 种中文方言/口音（官方口径 52 languages and dialects） | 官方 blog/README | A | 中文方言含安徽、东北、福建、甘肃、贵州、河北、河南、湖北、湖南、江西、宁夏、山东、陕西、山西、四川、天津、云南、浙江、粤语（港/穗）、吴语、闽南语 |
| A5 | 推理模式 | 离线/流式统一；流式仅 vLLM 后端；长音频最长 20 分钟；流式不支持 batch 与时间戳 | 官方 | A | 流式示例 `examples/example_qwen3_asr_vllm_streaming.py` |
| A6 | 许可 | Apache-2.0 | 官方 blog/元数据 | A | — |
| A7 | 0.6B 速度 | 平均 TTFT 低至 92ms；并发 128 时 1 秒转写 2000 秒语音（在线异步） | 官方 blog | A | 厂商自报，硬件/并发条件未展开 |
| A8 | 1.7B/0.6B WenetSpeech net/meeting | 1.7B：4.97/5.88；0.6B：5.97/6.88 | 官方 README 基准表 | A | vLLM、bf16、greedy、max_new_tokens=1024、不指定语言 |
| A9 | 1.7B/0.6B AISHELL-2 | 2.71 / 3.15 | 同上 | A | 同上 |
| A10 | 1.7B/0.6B LibriSpeech clean/other | 1.63/3.38；2.11/4.55 | 同上 | A | 同上 |
| A11 | 流式相对离线退化 | 1.7B 平均 2.69→3.33；0.6B 3.48→4.40 | 同上（LibriSpeech/Fleurs-en/Fleurs-zh 平均） | A | 同上 |
| A12 | 歌唱/带 BGM 识别 | 1.7B：EntireSongs-zh 13.91、en 14.60；M4Singer 5.98 | 官方 | A | 特定测试集 |
| A13 | ForcedAligner 能力 | 11 语言；文本-语音对齐；最长 5 分钟；NAR；字符/词级时间戳 | 官方 | A | 语言：中英粤法德意日韩葡俄西 |
| A14 | ForcedAligner 精度 | 平均 AAS 42.9ms（MFA-Labeled Raw）；中文 33.1ms；Human-Labeled Raw 27.8ms | 官方 README | A | 越低越好；对比 NFA/WhisperX/Monotonic-Aligner |
| A15 | Qwen3-ASR-Flash | 闭源 API 形态（百炼/DashScope 实时+文件转写） | 官方 README 链接（未取得 API 页正文） | A/D | 模型标识、价格、限流未核实 |
| A16 | Qwen3-ASR 量化 | 官方无 GGUF/ONNX；仅 Transformers/vLLM | 官方仓库 | A | CPU 部署需换模型或社区转换（D） |

## 2. Qwen3-TTS

| # | 事实 | 结论/数值 | 来源 | 等级 | 条件/备注 |
|---|---|---|---|---|---|
| B1 | 开源日期 | 2026-01-22（README News）；权重 HF 2026-01-21 | GitHub / HF | A | — |
| B2 | 模型矩阵 | 1.7B-VoiceDesign、1.7B-CustomVoice、1.7B-Base、0.6B-CustomVoice、0.6B-Base；Tokenizer-12Hz | 官方 README | A | VoiceDesign 仅 1.7B |
| B3 | 参数 | 0.6B / 1.7B | 官方 | A | — |
| B4 | 语言 | 中英日韩德法俄葡西意 10 种 + 方言音色 | 官方 | A | CustomVoice 9 音色中 5 中文 |
| B5 | 音色数 | 9 个（Vivian、Serena、Uncle_Fu、Dylan、Eric、Ryan、Aiden、Ono_Anna、Sohee） | 官方 README | A | 每音色有原生语言，可跨语种 |
| B6 | 克隆 | Base 支持 3 秒快速克隆；VoiceDesign 支持自然语言音色设计 | 官方 | A | — |
| B7 | 流式 | 5 个模型表格均标 ✅；但 Python 包示例未给流式 API | 官方 | A | 冲突/落差：README 说支持流式，vLLM-Omni 仅离线（见 D2） |
| B8 | 延迟 | 端到端合成延迟低至 97ms；单字输入即可出首包 | 官方 README | A | 硬件条件未在 README 展开 |
| B9 | Seed-TTS-eval test-zh CER | 12Hz-0.6B-Base 0.92；12Hz-1.7B-Base 0.77 | 官方表 | A | 零样本语音生成，WER 指标 |
| B10 | Seed-TTS-eval test-en WER | 0.6B 1.32；1.7B 1.24 | 官方表 | A | — |
| B11 | 中文 SIM | 0.6B 0.811；1.7B 0.799（Top-1 协议口径以表格为准） | 官方表 | A | 不同论文的 SIM 工具可能不同 |
| B12 | 12Hz Tokenizer | 16 码本、2048、12.5FPS；PESQ_WB 3.21、PESQ_NB 3.68、STOI 0.96、UTMOS 4.16、SIM 0.95 | 官方表 | A | — |
| B13 | 许可 | Apache-2.0 | 官方/元数据 | A | — |
| B14 | qwen3-tts-flash | API 模型；首包 97ms（第三方）；17 音色、9 方言（第三方） | 第三方网页 | B/D | 官方文档链接见 README；具体以百炼为准 |

## 3. Qwen3-Omni / Qwen2.5-Omni

| # | 事实 | 结论/数值 | 来源 | 等级 | 条件/备注 |
|---|---|---|---|---|---|
| C1 | Qwen3-Omni 发布日期 | 2025-09-22 | 官方 README News | A | — |
| C2 | 架构/参数 | MoE Thinker-Talker；30B 总参、3B 激活 | 官方 README | A | 模型名 Qwen3-Omni-30B-A3B |
| C3 | 开源权重 | Instruct、Thinking、Captioner | 官方 | A | Thinking 仅文本输出 |
| C4 | 语言 | 119 文本；19 语音输入（官方口径，README 列表仅 18 个名称）；10 语音输出 | 官方 | A | 语音输入含中文/粤语；输出含中文；官方数字与列表数量不一致，已在正文标注 |
| C5 | 许可 | GitHub LICENSE = Apache-2.0 | 官方 LICENSE | A | HF 元数据标签 `license:other`（冲突，见 D1） |
| C6 | 显存（Transformers、BF16、FlashAttention-2、理论最低） | Instruct：15s 视频 78.85GB、30s 88.52GB、60s 107.74GB、120s 144.81GB；Thinking：68.74/77.79/95.76/131.65GB | 官方 README | A | 非实际部署值；`disable_talker()` 省约 10GB |
| C7 | 音色 | Ethan（男）、Chelsie（女）、Aiden（男） | 官方 | A | 默认 Ethan |
| C8 | 实时 API | Qwen3-Omni-Flash，支持端到端实时交互（官方称 234ms 级首包，未在 README 核实） | 官方 API 文档入口 | A/D | 234ms 未取到原文，正文未采用 |
| C9 | Qwen2.5-Omni 尺寸 | 3B、7B（7B 另有 GPTQ-Int4、AWQ） | HF 元数据 | A | — |
| C10 | Qwen2.5-Omni 许可 | 7B：Apache-2.0；**3B：Qwen Research License（qwen-research，非商用）** | 官方 README/LICENSE 文件（2026-12-29 复核） | A | 主笔更正：3B 与 7B 许可不同，勿混用 |
| C11 | Qwen2.5-Omni 语言 | 中英及多语，支持语音输出 | 官方 | A | 具体语种数以模型卡为准 |

## 4. 其他 ASR 模型

| # | 事实 | 结论/数值 | 来源 | 等级 | 条件/备注 |
|---|---|---|---|---|---|
| D1 | Fun-ASR-Nano/Mlt-Nano 参数量 | 800M（0.8B） | Fun-ASR README | A | 另有 7.7B Fun-ASR（未开源） |
| D2 | Fun-ASR-Nano 语言 | 中英日 + 7 大方言（吴、粤、闽、客家、赣、湘、晋）+ 26 口音；MLT-Nano 31 语言 | 官方 README | A | — |
| D3 | Fun-ASR-Nano 基准 | AISHELL-1 1.80；AISHELL-2 2.75；WenetSpeech net 6.01 / meeting 6.60；LibriSpeech 1.76/4.33 | 官方 README | A | Fun-ASR 官方评测 |
| D4 | Fun-ASR 许可 | Apache-2.0（模型卡）；代码 Apache-2.0 | 官方 README / 元数据 | A | — |
| D5 | Fun-ASR CPU GGUF | encoder f16 + Qwen3-0.6B q4km + VAD 共约 955MB；约 1.28GB 首次下载（另一路径） | 官方 README | A | 官方 FunASR runtime v0.2.6 |
| D6 | Fun-ASR 流式 | vLLM Streaming SDK（chunk 720ms）+ WebSocket；vLLM 相对 PyTorch 16×（CER 8.06%→8.20%） | 官方 README | A | 184 文件、11541s 内部集 |
| D7 | GLM-ASR-Nano 参数/许可 | 1.5B；MIT | 官方 GitHub / 元数据 | A | — |
| D8 | GLM-ASR-Nano 语言 | 17 语言（WER≤20% 口径）；粤语与方言优化 | 官方 GitHub | A | 列表以 languages 图为准 |
| D9 | GLM-ASR-Nano 平均错误率 | 4.10（对比 Whisper V3 6.93） | Z.ai 研究页 | A | 数据集组合未在正文展开 |
| D10 | GLM-ASR-Nano AISHELL-1/Wenet meeting | 1.81 / 6.73；LibriSpeech 2.00/4.19 | Fun-ASR README 对比表 | B | 第三方复现口径 |
| D11 | SenseVoice-Small | 234M；中粤英日韩；SER/AED 富文本 | 官方仓库 | A | 许可元数据 `other`（D） |
| D12 | Paraformer-zh 参数 | 约 0.2B | Fun-ASR 对比表 | B | 论文口径 CER 1.95 待复核 |
| D13 | VibeVoice-ASR | 7B；MIT；60 分钟单次；50+ 语言；Who/When/What；热词 | 官方 README | A | 2026-01-21 |
| D14 | VibeVoice-ASR-BitNet | 4.62GB→1.58GB；I8_S+I2_S；3+ CPU 线程 RTF<1 | 官方 README | A | 2026-07-23，无 GPU |
| D15 | VibeVoice-ASR-Streaming | 1.5B/7B；10 语言；按 chunk 出字；热词 | 官方 README | A | 2026-09-03 |
| D16 | Voxtral Realtime 参数 | 4B（约 3.4B LM + 970M 音频编码器） | 官方模型卡 | A | — |
| D17 | Voxtral Realtime 延迟/语言 | 80ms–2.4s 可调；13 语言；推荐 480ms | 官方模型卡 | A | <500ms 宣传 |
| D18 | Voxtral Realtime 基准 | Fleurs 平均 8.72%@480ms、中文 10.45%；160ms 12.60%；2400ms 6.73% | 官方模型卡 | A | 同一模型不同延迟 |
| D19 | Voxtral Realtime 许可/显存 | Apache-2.0；BF16 vLLM 需 ≥16GB GPU；ExecuTorch 未测试 | 官方模型卡 | A | — |
| D20 | TeleSpeech 参数 | pretrain_base 0.09B、pretrain_large 0.3B、finetune 0.3B | 官方模型卡 | A | 开源仅 8 方言微调版 |
| D21 | TeleSpeech 基准 | pretrain_large：AISHELL-1 4.0、KeSpeech 8.1；方言 4.61–12.89 | 官方模型卡 | A | 需微调后使用 |
| D22 | TeleSpeech 许可 | README：社区许可，商用需申请；HF 标签 apache-2.0 | 官方 README/元数据 | A/D | 冲突（见 D4） |
| D23 | Dolphin 尺寸 | base 140M、small 372M（medium 910M、large 1.68B 未公开） | 官方模型卡 | A | — |
| D24 | Dolphin 能力 | 40 东方语言 + 22 中文方言；21 万小时；ASR/VAD/分段/LID；Apache-2.0 | 官方模型卡 | A | 平均 WER base 33.3 / small 25.2（多语口径） |
| D25 | FireRedASR | AED-L 1.1B、LLM-L 8.3B；Apache-2.0；AISHELL-1 0.54（第三方表） | 官方仓库/第三方表 | A/B | 无流式 |
| D26 | Kimi-Audio | 7B；MIT（派生部分 Apache-2.0）；AISHELL-1 0.71（第三方表） | HF/GitHub/第三方 | A/B | 理解为强项 |
| D27 | Parakeet/Canary | 0.6B / 1B；25 欧洲语言；CC-BY-4.0；不含中文 | HF 元数据/模型卡 | A | 需署名；WER 未逐项核实 |
| D28 | Moonshine | tiny 27M / base 61M；英语；MIT | 官方仓库 | A | 2026 年更新为 Moonshine Voice 工具包 |
| D29 | Cohere Transcribe | 03-2026（2026-03）；2.0/nano（2026-12-04）；Apache-2.0 | HF 元数据 | A | 参数/语言/基准未能访问（gated） |

## 5. 其他 TTS 模型

| # | 事实 | 结论/数值 | 来源 | 等级 | 条件/备注 |
|---|---|---|---|---|---|
| E1 | CosyVoice3-0.5B-2512 | 0.5B；9 语言 + 18 中文方言；双流式 150ms；Apache-2.0 | 官方 README/元数据 | A | 2025-12 |
| E2 | CosyVoice3 基准 | test-zh CER 1.21、SIM 78.0；RL 版 0.81；test-hard 6.71/5.44 | 官方 README | A | Seed-TTS eval 口径 |
| E3 | GLM-TTS | 1.5B；MIT；3–10 秒克隆；流式；中文为主+中英混；CER 1.03、SIM 76.1；RL 0.89/76.4 | 官方 README/元数据 | A | 2025-12-11；支持 Ascend NPU |
| E4 | VoxCPM2 | 2B；30 语言 + 9 中文方言；48kHz；RTF ~0.30（4090、~8GB VRAM）；Apache-2.0 | 官方 README | A | 2026-04；Nano-vLLM ~0.13 |
| E5 | VoxCPM llama.cpp-omni | Q8 RTF ~1.76（Apple M4 Pro/Metal） | 官方 README | A | 社区引擎 |
| E6 | VoxCPM1.5 / 0.5B | 0.6B（44.1kHz，~6GB VRAM，RTF ~0.15）/ 0.5B（16kHz，~5GB VRAM，RTF ~0.17） | 官方 README | A | 4090 口径 |
| E7 | Kokoro-82M | 82M；Apache-2.0；8 语言；24kHz；KPipeline；espeak-ng | 官方 README | A | 54 音色为第三方口径（B） |
| E8 | Kokoro-v1.1-zh | 中文版；Apache-2.0；HF 2025-02-27 | HF 元数据 | A | 音色数未在官方 README 列（B：第三方称 100+） |
| E9 | Piper 许可 | 旧 rhasspy/piper MIT；piper1-gpl 为 GPL-3.0 | 仓库/知识 | A | 版本差异，商用注意 |
| E10 | IndexTTS-2 / 2.5 | 2 约 1.5B；2.5 0.8B（2026-08）；RTF 2.5 bf16 0.2065、2.0 fp16 0.3257（4090）；许可 bilibili Model Use License | 官方 README | A | 商用需联系 |
| E11 | F5-TTS 许可 | 代码 MIT；权重 CC-BY-NC-4.0 | HF/PyPI | A | 非商用 |
| E12 | Spark-TTS | 0.5B；许可待核实 | 仓库/社区 | D | 商用前必查 |
| E13 | GPT-SoVITS v2Pro | MIT；少样本克隆；v2Pro 2025-06；参数量未官方标注（约 1B 级为估算） | HF/仓库 | A/C | — |
| E14 | Chatterbox | Multilingual V3；MIT；23 语言（官方宣传口径，未逐项核实）；5 秒克隆 | 官方仓库 | A/D | 延迟宣传为第三方（B） |
| E15 | Orpheus | 3B；~200ms 流式延迟（可降至 ~100ms） | 官方 HF/仓库 | A | 2025-03 |
| E16 | Kitten TTS Nano | 15M；Apache-2.0；ONNX | 官方 HF | A | v2 许可改为 Stellon Labs Community License（B，待核实） |
| E17 | Supertonic | 约 66M；31 语言；ONNX；CPU 本地 | 官网/社区 | B/D | 仓库已归档；许可见 D5 |
| E18 | Higgs Audio V2 | 3B；en/zh/de/ko；代码 Apache-2.0；权重 Boson 社区协议 | HF 模型卡摘要/第三方 | A/B | 权重许可非 Apache |
| E19 | MeloTTS | ~50M；MIT；CPU 实时 | 官方仓库 | A | 参数为约数（C） |

## 6. 音频/语音大模型

| # | 事实 | 结论/数值 | 来源 | 等级 | 条件/备注 |
|---|---|---|---|---|---|
| F1 | LFM3-Audio-2B 参数/许可 | 2B；LFM Open License v1.0 | 官方模型卡 | A | 非 OSI 许可 |
| F2 | LFM3-Audio-2B 模态 | 文本/音频输入 → 文本/24kHz 语音/交织；18 语音语言（含中文）；32K | 官方模型卡 | A | 英文语音聊天；多语 ASR/TTS/翻译 |
| F3 | LFM3-Audio-2B 延迟/编解码 | TTFT 低至 50ms；LiquidCodec 单 CPU 线程（Apple M4 Max）≈87× 实时；12 token/80ms | 官方模型卡 | A | 模型侧，不含端点/网络 |
| F4 | LFM3-Omni-2B | 2.17B；文本/图像/视频/音频 → 文本/24kHz 语音；32K；非推理；18 语音语言 | 官方模型卡 | A | GGUF/ONNX/OpenVINO/MLX |
| F5 | LFM3-Omni-2B 基准 | Qwen2.5-Omni-3B 对比：Daily-Omni 70.09 vs 58.81；MMAR 51.40 vs 54.41；英文 ASR 6.36 vs 6.30 | 官方模型卡 | A | 厂商自评 |
| F6 | MiniCPM-o 4.5 | 9B；Apache-2.0；全双工；中英双语实时语音；语音克隆；视频+音频 | 官方 README | A | 约 9.37B 为第三方口径（B） |
| F7 | MiniCPM-o 5.5 | 35B-A3B；2026-12-23 API；权重 coming soon | 官方 README | A | 截至核验日未开源权重 |
| F8 | MiniCPM-o 5.5 设备优化 | 内存 42.4→7.58GiB；P95 帧级决策延迟 2.28s→0.88s | 官方 README | A | 厂商口径；非 4.5 数据 |
| F9 | Step-Audio 2 mini | ~8B（据 config 推算）；Apache-2.0；中英；工具调用/副语言 | 官方模型卡/config | A/C | 参数量为推算（hidden 3584、28 层、FFN 18944、vocab 158720） |
| F10 | Step-Audio 2 mini 基准 | AISHELL 0.78；WenetSpeech net 4.82 / meeting 4.87；URO-Bench 中文 Basic 77.81 | 官方模型卡 | A | 自评 |
| F11 | GLM-4-Voice | 9B；基于 GLM-4-9B；流式、可打断；轮次式非全双工；许可未核实 | 官方仓库/第三方 | A/D | — |
| F12 | Kimi-Audio | 7B；MIT；音频理解/生成/对话 | 官方仓库 | A | — |
| F13 | Moshi | 7B；全双工；英语；CC-BY-4.0；~200ms | 官方/论文 | A | — |
| F14 | Ultravox | 8B 级；音频→文本；代码 MIT，权重受 Llama 基座条款约束（待核实） | 官方仓库 | A/D | 无语音输出 |
| F15 | Qwen2-Audio-7B | 7B；音频→文本；Apache-2.0 | 官方 | A | 无语音输出 |
| F16 | SALMONN | 7B/13B；研究许可待核实 | 官方 | A/D | 无语音输出 |

## 7. 辅助模块与合规

| # | 事实 | 结论/数值 | 来源 | 等级 | 条件/备注 |
|---|---|---|---|---|---|
| G1 | Silero VAD | MIT；8k/16k；ONNX | 官方仓库 | A | 常用 512 样本/32ms 帧（16k） |
| G2 | WebRTC VAD | BSD-3；8/16/32/48k；10/20/30ms 帧 | 官方 | A | GMM，噪声下误报高 |
| G3 | TEN VAD | 16k；hop 160/256（10/16ms）；官方称精度优于 WebRTC/Silero、计算更低 | 官方仓库 | A | 许可按仓库（Apache-2.0 系） |
| G4 | openWakeWord | Apache-2.0；ONNX/TFLite；可自训 | 官方 | A | — |
| G5 | Porcupine | 专有；免费额度；商用授权 | 官方 | A | — |
| G6 | Snowboy | 已停更/归档 | 社区事实 | A | 新项目勿用 |
| G7 | RNNoise | BSD-3；48kHz；10ms | 官方 | A | — |
| G8 | DeepFilterNet | 48kHz；实时降噪；许可 MIT 系 | 官方 | A | 模型卡为准 |
| G9 | pyannote.audio | 代码 MIT；权重 gated | 官方 | A | 需 HF 登录接受条款 |
| G10 | 3D-Speaker | Apache-2.0 | 官方 | A | — |
| G11 | sherpa-onnx TTS | 支持 Kokoro/Kitten/Piper/Supertonic 音色 | 官方仓库 | A | 2026 仍更新 |
| G12 | GB 45438-2025 | 发布 2025-02-28、实施 2025-09-01；现行 | 标准页 | A | 强制国标 |
| G13 | 《标识办法》 | 2025-03-14 发布、2025-09-01 施行 | 官方解读/CAC | A | 显式+隐式标识 |
| G14 | 《深度合成规定》 | 2023-01-10 施行 | 官方 | A | 标识义务 |
| G15 | 《生成式AI暂行办法》 | 2023-08-15 施行 | 官方 | A | — |
| G16 | EU AI Act 第 50 条 | 透明度义务 2026-08-02 起适用 | EUR-Lex | A | 合成内容机器可读标记、深度伪造披露 |

---

## 8. 存疑 / 冲突清单（需主笔或后续核实）

| 编号 | 问题 | 现状 | 建议处理 |
|---|---|---|---|
| D1 | Qwen3-Omni 许可 | GitHub LICENSE=Apache-2.0；HF 元数据标签 `license:other` | 以仓库 LICENSE + 模型卡为准；商用前让法务确认；报告中已注明 |
| D2 | Qwen3-TTS 流式 | README 表格 5 模型标 ✅，但 Python 示例无流式 API；vLLM-Omni 仅离线 | 关注官方仓库后续；实时场景先用 DashScope 实时 API 或 CosyVoice3 |
| D3 | Qwen3-Omni 234ms 首包 | 未取得官方原文（搜索摘要提及） | 正文未采用；需要时查官方博客/论文原文 |
| D4 | TeleSpeech 许可 | HF 标签 Apache-2.0；README 明确社区许可、商用需申请 | 按 README 执行；商用前联系 tele_ai@chinatelecom.cn |
| D5 | SenseVoiceSmall 许可 | HF 元数据 `other`；同组织 GGUF 为 Apache-2.0 | 查 SenseVoice 仓库模型许可原文 |
| D6 | Spark-TTS 许可 | 未取得权威原文 | 查仓库与权重模型卡；在确认前按非商用处理 |
| D7 | Supertonic 参数/许可 | 66M/31 语言为社区口径；仓库已归档 | 查最新迁移仓库与模型卡 |
| D8 | Kitten TTS v2 许可 | v1 Apache-2.0；v2 Stellon Labs 社区协议为第三方说法 | 查官方 LICENSE/模型卡 |
| D9 | Cohere Transcribe | gated，参数/语言/基准未知 | 通过 HF 授权账号读取模型卡或等论文 |
| D10 | Qwen3-ASR-Flash / Qwen3-TTS-Flash | API 模型标识/价格/限流未核实 | 查阿里云百炼控制台与文档 |
| D11 | Parakeet/Canary WER | 未逐项拉取模型卡基准 | 若用于选型，补官方表 |
| D12 | "74.9% Top-1 SIM" 等 TTS 数字 | 不同论文 SIM 工具不一致 | 自建测试集统一工具复测 |
| D13 | 本报告命令/代码 | 未在目标硬件实机运行 | 主笔做示例工程时逐条验证并回写 |
| D14 | LFM3 商用条款 | LFM Open License v1.0 未读全文 | 商用前读 LICENSE；确认收入/署名等限制 |
| D15 | MiniCPM-o 4.5 参数量 | 9B（官方）；9.37B（第三方） | 以官方 9B 为准，第三方数字仅注释 |
| D16 | Voxtral Realtime 中文质量 | 官方中文 Fleurs 10.45%@480ms，弱于 Qwen3-ASR；无中文口语/方言评测 | 中文为主不建议作主力 ASR |

## 9. 估算值清单（C 级）

| 项 | 估算依据 | 结果 |
|---|---|---|
| Qwen3-ASR-1.7B 显存/内存 | 1.7B×2B(bfloat16)=3.4GB；int8≈1.7GB；Q4≈1.0GB | bf16 3.4GB / int8 1.7GB / Q4 1.0GB（不含 KV/运行时） |
| Qwen3-ASR-0.6B | 0.6B×2=1.2GB；int8≈0.6GB；Q4≈0.4GB | 1.2 / 0.6 / 0.4GB |
| Whisper large-v3-turbo 体积 | 809M×2=1.6GB；int8≈0.8–0.9GB；q5≈0.6GB | — |
| Qwen3-TTS 0.6B/1.7B | 参数量×字节 | bf16 1.2/3.4GB；Q4 0.5/1.1GB 级 |
| Step-Audio 2 mini 参数量 | 12·L·h² + 嵌入（h=3584、L=28、FFN=18944、vocab=158720） | 约 8B |
| 端到端延迟预算 | 经验目标（VAD 300–500ms、ASR 100–300ms、LLM TTFT 150–500ms、TTS 首包 80–300ms、播放 20–80ms） | 合计 P50 ≈0.9–1.4s；P95 ≤1.8–2.2s |
| 量化后 CER 变化 | 工程经验（int8 +0.2–0.8pp；q4 +1–3pp） | 需用自有测试集验证 |
| 线程建议 | 经验（OMP/ORT/sherpa 4 线程；避免超订） | 需按核心数实测 |

## 10. 本次未核验 / 未读全文

- 未读：Qwen3-ASR 技术报告（arXiv 2601.21337）全文、Qwen3-TTS 报告（2601.15621）、Qwen3-Omni 报告（2509.17765）、Voxtral Realtime 报告（2602.11298）、LFM3 报告（2612.00514）、Fun-ASR 报告（2509.12508）、Step-Audio 2 报告（2507.16632）、GLM-TTS 报告（2512.14291）、IndexTTS-2.5 报告（2601.03888）、VoxCPM2 报告（2606.06928）、VibeVoice-ASR 报告（2601.18184 / 2609.02812 / 2607.21075）。
- 未拉取模型卡：Parakeet TDT 0.6B v3、Canary-1B-v2、Moonshine、Qwen2-Audio、SALMONN、Ultravox、HuggingFaceTB 语音模型、NVIDIA Nemotron 3.5 Transcribe 30B-A4B、IBM Granite Speech 5.0 2B、腾讯 LIVoice-Simul-4B、Ming-3.0 系列。
- 未实测：所有延迟、RTF、显存、CER/WER 均为来源引用或估算；没有在 RK3588、树莓派、Jetson、笔记本 CPU、手机 NPU 上运行。
- 未取得：Cohere Transcribe 模型卡正文；Qwen3-ASR-Flash / Qwen3-TTS-Flash 官方价格页；Qwen3-Omni 234ms 原文；Spark-TTS 许可原文；Supertonic 最新仓库；Kitten v2 许可原文；LFM Open License v1.0 全文。
- 合规仅为技术调研层面的梳理，不构成法律意见；具体业务需法务按上线地区与形态复核。

## 11. 建议主笔在示例工程中优先验证的 10 项

1. Qwen3-ASR-0.6B/1.7B 在目标 GPU/CPU 上的首字与尾点延迟、int8/bf16 显存。
2. Fun-ASR-Nano GGUF（llama.cpp）在 x86 CPU 与 ARM（RK3588/树莓派）上的 RTF、内存、热词效果。
3. SenseVoice-Small int8 在 sherpa-onnx 上的中文 CER 与 RTF（含噪声/远场）。
4. Kokoro v1.1-zh 与 Piper zh_CN 的首包延迟、音质、ARM 可行性。
5. Qwen3-TTS-0.6B-CustomVoice / Base 在 8GB/16GB GPU 上的首包、克隆相似度、显存。
6. CosyVoice2/3 流式在 8GB GPU 上的首包与句间 gap。
7. LFM3-Audio-2B（ONNX INT4 / GGUF Q4）在 8GB/16GB 设备上的 TTFT、中文对话质量、幻觉率。
8. LFM3-Omni-2B（OpenVINO INT4）在 Intel PC 上的调用链。
9. VibeVoice-ASR-BitNet 在 4 核 CPU 上的长音频 RTF 与内存。
10. 自建 100–200 条中文任务集，对比"流水线 vs 端到端"的任务成功率、P95 延迟、打断响应。
