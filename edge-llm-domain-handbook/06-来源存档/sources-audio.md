# 来源存档：端侧语音输入输出与音频大模型（sources-audio）

> 配套报告：[06-语音输入输出.md](E:/AI_WORK/AI_DEV_LLM/edge-llm-domain-handbook/01-调研资料/06-语音输入输出.md)
> 核验表：[facts-audio.md](E:/AI_WORK/AI_DEV_LLM/edge-llm-domain-handbook/05-验证与记录/facts-audio.md)
> 统一访问日期：**2026-12-29**（时区 Asia/Shanghai）
> 说明：本文件记录本次调研实际读取或检索到的一级/二级来源、访问方式（web_fetch / web_search / 本地元数据）、提取的关键事实与可信度备注。搜索结果只作线索，关键数字优先用一级来源（官方 README、模型卡、LICENSE、HF 元数据）。

---

## 1. 本地元数据（一级，本次快照）

| 来源 | 路径 | 用途 | 备注 |
|---|---|---|---|
| Hugging Face 元数据快照 | `E:/AI_WORK/AI_DEV_LLM/edge-llm-domain-handbook/06-来源存档/hf_metadata_2026-12-29.json` | 核实模型 id、createdAt、license 标签、pipeline 标签、量化/GGUF/ONNX/MLX 派生版本 | 25 个组织、6272 条模型记录；`createdAt` 为 HF 仓库创建时间，不等同官方发布日期；license 标签有时与仓库 LICENSE 不一致（已单列存疑） |

**从快照提取的关键记录（原文）**

| 模型 | createdAt | tags（节选） |
|---|---|---|
| Qwen/Qwen3-ASR-1.7B | 2026-01-28T03:22:40Z | safetensors, automatic-speech-recognition, license:apache-2.0 |
| Qwen/Qwen3-ASR-0.6B | 2026-01-28T03:15:39Z | 同上 |
| Qwen/Qwen3-ASR-1.7B-hf / 0.6B-hf | 2026-06-26 | 同上（原生 Transformers 版） |
| Qwen/Qwen3-ForcedAligner-0.6B | 2026-01-28T03:29:54Z | automatic-speech-recognition, license:apache-2.0 |
| Qwen/Qwen3-TTS-12Hz-0.6B/1.7B-Base/CustomVoice/VoiceDesign | 2026-01-21 | text-to-speech, license:apache-2.0 |
| Qwen/Qwen3-TTS-Tokenizer-12Hz | 2026-01-21 | license:apache-2.0 |
| Qwen/Qwen3-Omni-30B-A3B-Instruct/Thinking/Captioner | 2025-09-15 ~ 2025-09-20 | any-to-any, license:other |
| Qwen/Qwen2.5-Omni-3B / 7B | 2025-04-30 / 2025-03-22 | any-to-any, license:other |
| Qwen/Qwen2-Audio-7B-Instruct | 2024-07-31 | audio-text-to-text, license:apache-2.0 |
| FunAudioLLM/Fun-ASR-Nano-2512 | 2025-12-15 | automatic-speech-recognition, license:apache-2.0 |
| FunAudioLLM/Fun-ASR-MLT-Nano-2512 | 2025-12-15 | license:apache-2.0 |
| FunAudioLLM/Fun-CosyVoice3-0.5B-2512 | 2025-12-11 | text-to-speech, license:apache-2.0 |
| FunAudioLLM/CosyVoice2-0.5B | 2025-07-29 | license:apache-2.0 |
| FunAudioLLM/SenseVoiceSmall | 2024-07-03 | automatic-speech-recognition, license:other |
| FunAudioLLM/SenseVoiceSmall-GGUF | 2026-06-20 | license:apache-2.0 |
| microsoft/VibeVoice-ASR | 2026-01-21 | license:mit |
| microsoft/VibeVoice-ASR-BitNet | 2026-07-24 | gguf, license:mit |
| microsoft/VibeVoice-ASR-Streaming-1.5B / 7B | 2026-09-02 | license:mit |
| zai-org/GLM-ASR-Nano-2512 | 2025-12-09 | license:mit |
| zai-org/GLM-TTS | 2025-12-10 | license:mit |
| zai-org/glm-4-voice-9b | 2024-10-24 | 无 license 标签 |
| mistralai/Voxtral-Mini-4B-Realtime-2602 | 2026-01-21 | license:apache-2.0 |
| mistralai/Voxtral-4B-TTS-2603 | 2025-11-17 | license:cc-by-nc-4.0 |
| nvidia/parakeet-tdt-0.6b-v3 | 2025-08-04 | license:cc-by-4.0 |
| nvidia/canary-1b-v2 | 2025-08-04 | license:cc-by-4.0 |
| moonshotai/Kimi-Audio-7B(-Instruct) | 2025-04-25 | license:mit |
| LiquidAI/LFM3-Audio-2B | 2026-09-08 | license:other（LFM Open License v1.0） |
| LiquidAI/LFM3-Omni-2B | 2026-10-21 | license:other |
| openbmb/MiniCPM-o-4_5 | 2026-02-03 | any-to-any, license:apache-2.0 |
| openbmb/VoxCPM2 | 2026-04-03 | license:apache-2.0 |
| hexgrad/Kokoro-82M / Kokoro-82M-v1.1-zh | 2024-12-26 / 2025-02-27 | license:apache-2.0 |
| CohereLabs/cohere-transcribe-03-2026 | 2026-03-24 | license:apache-2.0 |
| CohereLabs/cohere-transcribe-2.0 / -nano | 2026-12-04 | license:apache-2.0 |
| ibm-granite/granite-speech-5.0-2b | 2026-10-07 | license:apache-2.0（未纳入正文） |
| nvidia/Nemotron-3.5-Transcribe-30B-A4B | 2026-10-07 | license:other（未纳入正文） |
| nvidia/parakeet_realtime_eou_120m-v1 | 2025-10-10 | license:other（未纳入正文） |
| tencent/LIVoice-Simul-4B | 2026-12-14 | license:apache-2.0（未纳入正文） |

> 备注：快照还显示 `Qwen/Qwen3-TTS-12Hz-1.7B-Base` 的 tags 缺少 `text-to-speech`（仅 license:apache-2.0），但官方 README 明确其为 Base TTS 模型；以官方为准。

---

## 2. Qwen 系列（一级来源）

### 2.1 Qwen3-ASR / Qwen3-ForcedAligner

| 来源 | 类型 | 访问 | 提取要点 |
|---|---|---|---|
| Alibaba Cloud Community 博客《Qwen3-ASR & Qwen3-ForcedAligner is Now Open Sourced》<https://www.alibabacloud.com/blog/qwen3-asr-%26-qwen3-forcedaligner-is-now-open-sourced-robust-streaming-and-multilingual_602843> | 官方（阿里云社区转载 Qwen 博客） | web_fetch，2026-12-29 | 发布日期 2026-01-30；0.6B/1.7B 支持 52 种语言/口音（30 语言 + 22 方言）；离线/流式统一；单条长音频最长 20 分钟；0.6B 平均 TTFT 低至 92ms（在线异步、并发 128）；并发 128 下 1 秒转写 2000 秒语音；ForcedAligner 11 语言、5 分钟、NAR；Apache-2.0；基准图与歌唱识别 WER 13.91%/14.60% |
| Qwen3-ASR GitHub README <https://github.com/QwenLM/Qwen3-ASR>（raw） | 一级官方 | web_fetch，2026-12-29 | News：2026-01-29 发布；2026-06-26 原生 Transformers 支持（含 torch.compile）；完整基准表；Transformers/vLLM 代码；`qwen-asr-serve`；流式仅 vLLM；DashScope API 文档入口；微调、Docker、Finetuning |
| 官方论文链接（README 内）<https://arxiv.org/abs/2601.21337> | 一级 | 仅链接，未读全文 | 技术报告 |
| 官方博客 <https://qwen.ai/blog?id=qwen3asr> | 一级 | 仅链接 | 同源 |

**Qwen3-ASR 官方基准摘录（vLLM、bf16、greedy、max_new_tokens=1024、不指定语言）**

| 测试集 | Whisper-large-v3 | Fun-ASR-MLT-Nano | Qwen3-ASR-0.6B | Qwen3-ASR-1.7B |
|---|---|---|---|---|
| LibriSpeech clean / other | 1.51 / 3.97 | 1.68 / 4.03 | 2.11 / 4.55 | 1.63 / 3.38 |
| WenetSpeech net / meeting | 9.86 / 19.11 | 6.35 / — | 5.97 / 6.88 | 4.97 / 5.88 |
| AISHELL-2 test | 5.06 | — | 3.15 | 2.71 |
| Fleurs-zh | 4.09 | 3.51 | 2.88 | 2.41 |
| CV-zh | 12.91 | 6.20 | 6.89 | 5.35 |
| KeSpeech | 28.79 | — | 7.08 | 5.10 |
| Fleurs-yue | 9.18 | — | 5.79 | 3.98 |
| WenetSpeech-Yue short/long | 32.26 / 46.64 | — | 7.54 / 9.92 | 5.82 / 8.85 |
| WenetSpeech-Chuan easy/hard | 14.35 / 26.80 | — | 13.92 / 24.45 | 11.99 / 21.63 |

流式 vs 离线（官方表）：1.7B 平均 WER 2.69 → 3.33；0.6B 3.48 → 4.40（LibriSpeech/Fleurs-en/Fleurs-zh 平均）。

### 2.2 Qwen3-TTS

| 来源 | 类型 | 访问 | 提取要点 |
|---|---|---|---|
| Qwen3-TTS GitHub README <https://github.com/QwenLM/Qwen3-TTS>（raw） | 一级官方 | web_fetch，2026-12-29 | 2026-01-22 发布 0.6B/1.7B；5 个开源模型（Base/CustomVoice/VoiceDesign）；10 语言；9 音色（Vivian、Serena、Uncle_Fu、Dylan、Eric、Ryan、Aiden、Ono_Anna、Sohee）；3 秒克隆；97ms 端到端延迟；流式（表中 5 模型均 ✅）；vLLM-Omni 当前仅离线；Seed-TTS-eval/CV3-Eval/InstructTTSEval 表；tokenizer 12Hz、16 码本、2048、12.5FPS、PESQ_WB 3.21、UTMOS 4.16、SIM 0.95 |
| 官方博客 <https://qwen.ai/blog?id=qwen3tts-0115> | 一级 | 仅链接 | 发布说明 |
| 技术报告 <https://arxiv.org/abs/2601.15621> | 一级 | 仅链接 | 技术报告 |
| MarkTechPost 报道 <https://marktechpost.com/2026/01/22/qwen-researchers-release-qwen3-tts-an-open-multilingual-tts-suite-with-real-time-latency-and-fine-grained-voice-control> | 二级 | 搜索结果 | 用于交叉确认 12Hz tokenizer、0.6B/1.7B、5 个模型（2026-01-23） |
| Together AI 博客 <https://together.ai/blog/qwen3-tts> | 二级 | 搜索结果 | 提及 10 语言、首包 97ms（2026-11-20） |
| qwen3-tts-flash 第三方资料 <https://xugj520.cn/en/archives/qwen3-tts-flash-chinese-tts-engine.html>、<https://aimlapi.com/models/qwen3-tts-flash> | 三级 | 搜索结果 | 17 音色、9 方言、97ms、价格（未采信价格；仅作 API 存在线索） |

### 2.3 Qwen3-Omni / Qwen2.5-Omni

| 来源 | 类型 | 访问 | 提取要点 |
|---|---|---|---|
| Qwen3-Omni GitHub README <https://github.com/QwenLM/Qwen3-Omni>（raw） | 一级官方 | web_fetch，2026-12-29 | 2025-09-22 发布；119 文本语言、19 语音输入、10 语音输出；Thinker-Talker；3 音色；`disable_talker()` 省约 10GB；BF16 最低显存表：Instruct 15s 78.85GB / 120s 144.81GB；Thinking 68.74GB；vLLM-Omni/DashScope；评测表（WenetSpeech 4.69/5.89 等） |
| Qwen3-Omni LICENSE <https://github.com/QwenLM/Qwen3-Omni/blob/main/LICENSE> | 一级官方 | web_fetch，2026-12-29 | Apache License 2.0（Copyright 2025 Alibaba Cloud） |
| Qwen3-Omni HF 元数据 | 本地快照 | 2026-12-29 | tags 为 `license:other`（与 LICENSE 不一致，已列存疑） |
| Qwen2.5-Omni LICENSE <https://github.com/QwenLM/Qwen2.5-Omni/blob/main/LICENSE> | 一级官方 | web_search 摘要 | Apache License 2.0 |
| Qwen2.5-Omni-3B/7B HF 元数据 | 本地快照 | 2026-12-29 | 3B（2025-04-30）、7B（2025-03-22）、7B-GPTQ-Int4/AWQ；license:other 标签 |

---

## 3. ASR 非 Qwen 模型

| 来源 | 类型 | 访问 | 提取要点 |
|---|---|---|---|
| Fun-ASR GitHub README <https://github.com/FunAudioLLM/Fun-ASR>（raw） | 一级官方 | web_fetch，2026-12-29 | Fun-ASR-Nano 800M、Fun-ASR-MLT-Nano 800M；Nano 中英日 + 7 方言 + 26 口音；MLT 31 语言；Apache-2.0（模型卡）；vLLM Streaming SDK（chunk 720ms）、WebSocket；llama.cpp GGUF（encoder f16 + qwen3-0.6b q4km，约 955MB 含 VAD）；AISHELL-1 1.80、AISHELL-2 2.75、WenetSpeech net 6.01 / meeting 6.60、LibriSpeech 1.76/4.33；行业集平均 16.72；远场高噪 93%；热词、ITN、token 时间戳；第三方对比表（FireRedASR、GLM-ASR、Kimi-Audio 等） |
| FunASR 仓库 <https://github.com/modelscope/FunASR> | 一级 | 搜索/链接 | 工具链、SenseVoice/Paraformer 生态 |
| SenseVoice GitHub <https://github.com/FunAudioLLM/SenseVoice> | 一级 | 链接 | 234M、5 语言、SER/AED；许可需核对 |
| faster-whisper <https://github.com/SYSTRAN/faster-whisper> | 一级 | 知识/链接 | CTranslate2、int8、VAD、batched |
| whisper.cpp <https://github.com/ggml-org/whisper.cpp> | 一级 | 链接 | C/C++、ggml 量化、whisper-cli/quantize |
| OpenAI Whisper <https://github.com/openai/whisper> | 一级 | 链接 | 99 语言、30s 窗口、MIT |
| VibeVoice GitHub README <https://github.com/microsoft/VibeVoice>（raw） | 一级官方 | web_fetch，2026-12-29 | 2026-01-21 开源 VibeVoice-ASR（7B）；60 分钟单次；50+ 语言；Who/When/What；热词；2026-07-23 BitNet 4.62GB→1.58GB、3+ CPU 线程 RTF<1；2026-09-03 Streaming（1.5B/7B、10 语言）；MIT |
| GLM-ASR GitHub README <https://github.com/zai-org/GLM-ASR>（raw） | 一级官方 | web_fetch，2026-12-29 | GLM-ASR-Nano-2512 1.5B；17 语言；方言/低音量优化；开源模型平均错误率 4.10；AISHELL-1 1.81、Wenet meeting 6.73、LibriSpeech 2.00/4.19（Fun-ASR 表）；MIT；Transformers 5.0/SGLang |
| GLM-ASR-Nano-2512 HF <https://huggingface.co/zai-org/GLM-ASR-Nano-2512> | 一级 | 搜索结果 | 1.5B、MIT |
| Z.ai 研究页 <https://www.zhipuai.cn/zh/research/149> | 一级 | 搜索结果 | 平均错误率 4.10 vs Whisper V3 6.93；方言/低音量优势 |
| Voxtral Mini 4B Realtime 2602 HF README <https://huggingface.co/mistralai/Voxtral-Mini-4B-Realtime-2602>（raw） | 一级官方 | web_fetch，2026-12-29 | 4B（3.4B LM + 970M 编码器）；13 语言；延迟 80ms–2.4s 可调；480ms 时 Fleurs 平均 8.72%、中文 10.45%；160ms 12.60%；Apache-2.0；vLLM/Transformers≥5.2/ExecuTorch（未测试）；BF16 需 ≥16GB 显存；开源替代实现 voxtral.c/mlx-audio 等 |
| FireRedASR <https://github.com/FireRedTeam/FireRedASR> | 一级 | 搜索结果 | 2025-01 发布；AED-L 1.1B、LLM-L 8.3B；Apache-2.0；第三方表 AISHELL-1 0.54、WenetSpeech 4.94/4.95 |
| Dolphin HF README <https://huggingface.co/DataoceanAI/dolphin-base>（raw） | 一级官方 | web_fetch，2026-12-29 | base 140M（avg WER 33.3）、small 372M（25.2）、medium 910M/large 1.68B 未公开；40 东方语言 + 22 中文方言；21 万小时；ASR/VAD/分段/LID；Apache-2.0；pip `dataoceanai-dolphin` |
| TeleSpeech-ASR1.0 HF README <https://huggingface.co/Tele-AI/TeleSpeech-ASR1.0>（raw） | 一级官方 | web_fetch，2026-12-29 | pretrain_base 0.09B、pretrain_large 0.3B、finetune_large_kespeech 0.3B；30 万小时；30 方言（开源仅 8 方言微调）；CER：pretrain_large AISHELL-1 4.0、KeSpeech 8.1；方言 4.61–12.89；README 明确社区许可、商用需申请（HF license 标签 apache-2.0，冲突） |
| Kimi-Audio <https://github.com/MoonshotAI/Kimi-Audio>；<https://huggingface.co/moonshotai/Kimi-Audio-7B> | 一级 | 搜索结果 | 7B；基于 Qwen2.5-7B；音频理解/生成/对话；MIT（派生 Apache-2.0）；第三方表 AISHELL-1 0.71、WenetSpeech 6.45/6.24 |
| Cohere Transcribe 模型卡 <https://huggingface.co/CohereLabs/cohere-transcribe-03-2026> | 一级（gated） | web_fetch 失败（401） | 仅确认存在、Apache-2.0（元数据）、2026-03-24；2.0/nano 于 2026-12-04；参数/语言/基准未取得 |
| Cohere Transcribe 第三方评测（知乎）<https://zhuanlan.zhihu.com/p/2022040414195033456> | 三级 | 搜索结果 | 中英混说讨论；未采信具体数字 |
| NVIDIA Parakeet TDT 0.6B v3 <https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3>；Canary-1B-v2 <https://huggingface.co/nvidia/canary-1b-v2> | 一级（模型卡） | 仅元数据/链接 | 0.6B/1B；25 欧洲语言；CC-BY-4.0；不含中文 |
| Moonshine <https://github.com/moonshine-ai/moonshine> | 一级 | 搜索结果 | 2026-10 更新为 Moonshine Voice 工具包；tiny/base 27M/61M；MIT |
| 腾讯/阿里其他模型（Tencent LIVoice-Simul-4B、NVIDIA Nemotron 3.5 Transcribe 30B-A4B、IBM Granite Speech 5.0 2B） | 本地快照 | 2026-12-29 | 存在但未纳入正文；可作为后续调研 |

---

## 4. TTS 非 Qwen 模型

| 来源 | 类型 | 访问 | 提取要点 |
|---|---|---|---|
| CosyVoice GitHub README <https://github.com/FunAudioLLM/CosyVoice>（raw） | 一级官方 | web_fetch，2026-12-29 | CosyVoice3-0.5B-2512（2025-12）；9 语言 + 18 中文方言/口音；150ms 双流式；发音修补（拼音/CMU）；文本规范化；Instruct；评测表（test-zh CER 1.21、SIM 78.0、RL 0.81；test-hard 6.71/5.44；对比 VoxCPM 0.93、GLM-TTS 1.03、IndexTTS2 1.03、Higgs V2 1.50 等）；vLLM 0.11+/TensorRT-LLM |
| GLM-TTS GitHub README <https://github.com/zai-org/GLM-TTS>（raw） | 一级官方 | web_fetch，2026-12-29 | 2025-12-11 开源；1.5B；3–10 秒克隆；流式；多奖励 RL（CER 1.03→0.89，SIM 76.1→76.4）；Phoneme-in 多音字控制；中文为主+中英混；Ascend NPU 步骤；MIT（元数据） |
| VoxCPM GitHub README <https://github.com/OpenBMB/VoxCPM>（raw） | 一级官方 | web_fetch，2026-12-29 | VoxCPM2 2B（2026-04）：30 语言 + 9 中文方言、48kHz、Voice Design、克隆、Apache-2.0；RTF ~0.30（4090，~8GB VRAM）、Nano-vLLM ~0.13；llama.cpp-omni Q8 RTF ~1.76（Apple M4 Pro/Metal）；VoxCPM1.5 0.6B / VoxCPM-0.5B 参数与 RTF；Seed-TTS-eval/CV3-eval 表；vLLM-Omni OpenAI 兼容 API |
| Kokoro GitHub README <https://github.com/hexgrad/kokoro>（raw） | 一级官方 | web_fetch，2026-12-29 | 82M；Apache-2.0；`pip install kokoro`；KPipeline lang_code（a/b/e/f/h/i/j/p/z）；24kHz；espeak-ng 依赖；misaki G2P |
| Kokoro 第三方资料 <https://kokoroweb.app/zh> | 三级 | 搜索结果 | 8 语言、54 音色（用于确认数量，官方 README 未列数量） |
| Piper <https://github.com/rhasspy/piper>；piper1-gpl <https://github.com/OHF-Voice/piper1-gpl> | 一级 | 链接/知识 | 旧 MIT；2025 后 piper1-gpl 为 GPL-3.0；ONNX；zh_CN-huayan-medium |
| IndexTTS GitHub README <https://github.com/index-tts/index-tts>（raw） | 一级官方 | web_fetch，2026-12-29 | IndexTTS-2（2025-09，约 1.5B）、IndexTTS-2.5（2026-08，0.8B，中英日西阿）；情绪控制（音频/向量/文本）；语速 0.5–2.0；拼音/CMU/Kana；RTF：2.5 bf16 0.2065、2.0 fp16 0.3257（4090）；许可为 bilibili Model Use License（商用联系）；vLLM recipe |
| F5-TTS <https://github.com/SWivid/F5-TTS>；<https://huggingface.co/SWivid/F5-TTS> | 一级 | 搜索结果 | 代码 MIT；权重 CC-BY-NC-4.0 |
| Spark-TTS <https://github.com/SparkAudio/Spark-TTS> | 一级 | 链接 | 0.5B；许可待核实 |
| GPT-SoVITS <https://github.com/RVC-Boss/GPT-SoVITS>；<https://huggingface.co/lj1995/GPT-SoVITS> | 一级 | 搜索结果 | v2Pro（2025-06）；MIT；少样本克隆 |
| Chatterbox <https://github.com/resemble-ai/chatterbox> | 一级 | 搜索结果 | Multilingual V3；MIT；23 语言；5 秒克隆 |
| Orpheus <https://github.com/canopyai/Orpheus-TTS>；<https://huggingface.co/canopylabs/orpheus-3b-0.1-ft> | 一级 | 搜索结果 | 3B（Llama）；~200ms 流式延迟（可降至 ~100ms）；2025-03-18 |
| Kitten TTS <https://github.com/KittenML/KittenTTS>；<https://huggingface.co/KittenML/kitten-tts-nano-0.1> | 一级 | 搜索结果 | v1 Nano 15M；Apache-2.0；ONNX；v2 许可改为 Stellon Labs Community License（第三方说法） |
| Higgs Audio V2 <https://huggingface.co/bosonai/higgs-tts-2-3b-base> | 一级（模型卡摘要） | 搜索结果 | 3B；en/zh/de/ko；代码 Apache-2.0；权重 Boson Higgs Audio 2 Community License |
| Supertonic <https://github.com/supertone-oss-archive/supertonic>；<https://supertonic.app/zh-CN> | 一级/二级 | 搜索结果 | 66M、31 语言、ONNX、本地运行；2026 已归档迁移；许可与 2026 版本待核实 |
| MeloTTS <https://github.com/myshell-ai/MeloTTS> | 一级 | 链接/知识 | ~50M（约数）；MIT；CPU 实时；中英日韩西法（英文多口音，含美/英/澳/印/巴西） |

---

## 5. 音频/语音大模型

| 来源 | 类型 | 访问 | 提取要点 |
|---|---|---|---|
| LFM3-Audio-2B HF README <https://huggingface.co/LiquidAI/LFM3-Audio-2B>（raw） | 一级官方 | web_fetch，2026-12-29 | 2B；文本/音频输入；文本/24kHz 语音/交织输出；32K；18 语音语言（含中文）；LFM Open License v1.0；TTFT 低至 50ms；LiquidCodec 单 CPU 线程 Apple M4 Max 约 87× 实时；ASR/TTS/VoiceBench/MMAR 表；英文语音聊天；llama.cpp/ONNX/MLX/vLLM/SGLang |
| LFM3-Omni-2B HF README <https://huggingface.co/LiquidAI/LFM3-Omni-2B>（raw） | 一级官方 | web_fetch，2026-12-29 | 2.17B；文本/图像/视频/音频输入；文本/24kHz 语音/交织输出；32K；18 语音语言；LFM Open License v1.0；非推理；GGUF（llama.cpp 实时语音服务）、ONNX、OpenVINO INT4/INT8/FP16、MLX；Benchmark 对比 Qwen2.5-Omni-3B/7B |
| LFM3 发布博客 <https://www.liquid.ai/blog/lfm3> | 一级 | web_fetch 超时（未取得） | 仅通过模型卡引用；发布日期 2026-10-27 来自搜索结果 |
| LFM3 技术报告 <https://arxiv.org/abs/2612.00514> | 一级 | 链接 | 未读 |
| MiniCPM-o GitHub README <https://github.com/OpenBMB/MiniCPM-o>（raw） | 一级官方 | web_fetch，2026-12-29 | MiniCPM-o 4.5：9B、Apache-2.0、全双工、中英双语实时语音、克隆；MiniCPM-o 5.5：35B-A3B、2026-12-23 API、权重 coming soon；LES 2.0（42.4→7.58GiB，P95 2.28s→0.88s，5.5 口径）；部署 HF/vLLM/SGLang/Ollama/llama.cpp |
| MiniCPM-o 第三方参数页 <https://ai-opensource.com/models/minicpm-o-4-5> | 三级 | 搜索结果 | 9.37B；SigLIP2 + Whisper-medium + CosyVoice2 + Qwen3-8B |
| Step-Audio 2 mini HF README <https://huggingface.co/stepfun-ai/Step-Audio-2-mini>（raw） | 一级官方 | web_fetch，2026-12-29 | Apache-2.0；中英；ASR 基准（AISHELL 0.78、WenetSpeech 4.82/4.87 等）；URO-Bench、MMAU、副语言、工具调用；部署 Transformers 4.49 |
| Step-Audio 2 mini config <https://huggingface.co/stepfun-ai/Step-Audio-2-mini/raw/main/config.json> | 一级官方 | web_fetch，2026-12-29 | hidden 3584、28 层、vocab 158720、FFN 18944 → 推算约 8B |
| GLM-4-Voice <https://github.com/zai-org/GLM-4-Voice> | 一级 | 搜索结果 | 9B；基于 GLM-4-9B；解码器基于 CosyVoice；流式、可打断；轮次式非全双工 |
| Kimi-Audio <https://github.com/MoonshotAI/Kimi-Audio> | 一级 | 搜索结果 | 7B；音频理解/生成/对话；MIT |
| Moshi <https://github.com/kyutai-labs/moshi> | 一级 | 链接/知识 | 7B；全双工；英语；CC-BY-4.0；~200ms |
| Kyutai <https://kyutai.org/> | 一级 | 搜索结果 | Unmute 开源语音栈（2025） |
| Ultravox <https://github.com/fixie-ai/ultravox>；<https://www.ultravox.ai/> | 一级 | 搜索结果 | 8B 级；音频→文本；MIT；公司化 |
| Qwen2-Audio <https://github.com/QwenLM/Qwen2-Audio> | 一级 | 链接 | 7B；Apache-2.0；音频→文本 |
| SALMONN <https://github.com/bytedance/SALMONN> | 一级 | 链接 | 7B/13B；研究型 |

---

## 6. 辅助模块与工具

| 来源 | 类型 | 访问 | 提取要点 |
|---|---|---|---|
| sherpa-onnx <https://github.com/k2-fsa/sherpa-onnx> | 一级 | 搜索结果 | ASR/TTS/KWS；Kokoro/Kitten/Piper/Supertonic 音色；SenseVoice/Paraformer/Zipformer/Whisper/Moonshine；C++/Python/Android/iOS；Apache-2.0 |
| sherpa 文档 <https://k2-fsa.github.io/sherpa/> | 一级 | 搜索结果 | 2026 年仍在更新（Zipformer 等） |
| TEN VAD <https://github.com/TEN-framework/ten-vad> | 一级 | 搜索结果 | 16kHz；hop 160/256（10/16ms）；官方称精度优于 WebRTC/Silero、计算更低 |
| Silero VAD <https://github.com/snakers4/silero-vad> | 一级 | 知识/链接 | MIT；8k/16k；ONNX |
| openWakeWord <https://github.com/dscripka/openWakeWord> | 一级 | 链接 | Apache-2.0；ONNX/TFLite；可自训 |
| Porcupine <https://github.com/Picovoice/porcupine> | 一级 | 链接 | 专有；免费额度；商用授权 |
| Snowboy <https://github.com/seasalt-ai/snowboy> | 一级 | 知识 | 已停更/归档 |
| RNNoise <https://github.com/xiph/rnnoise> | 一级 | 链接 | BSD-3；48kHz、10ms |
| DeepFilterNet <https://github.com/Rikorose/DeepFilterNet> | 一级 | 链接 | 48kHz、实时降噪 |
| pyannote.audio <https://github.com/pyannote/pyannote-audio> | 一级 | 链接 | MIT 代码；权重 gated |
| 3D-Speaker <https://github.com/modelscope/3D-Speaker> | 一级 | 链接 | Apache-2.0 |
| WebRTC APM / SpeexDSP | 一级 | 知识 | AEC3/NS/AGC；BSD-3 |
| WeTextProcessing <https://github.com/wenet-e2e/WeTextProcessing> | 一级 | 知识 | 中文 ITN/文本规范化 |
| AudioSeal <https://github.com/facebookresearch/audioseal> | 一级 | 知识 | MIT；音频水印 |
| pipecat Smart Turn <https://github.com/pipecat-ai/smart-turn> | 一级 | 知识 | 语义端点检测 |

---

## 7. 合规来源

| 来源 | 类型 | 访问 | 提取要点 |
|---|---|---|---|
| GB 45438-2025 标准页 <https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=F32EA2A561F1886CD8D606513512D547> | 一级官方 | web_search 摘要，2026-12-29 | 标准号 GB 45438-2025；中文名《网络安全技术 人工智能生成合成内容标识方法》；发布 2025-02-28、实施 2025-09-01；现行 |
| 中央网信办专家解读 <https://www.cac.gov.cn/2025-09/05/c_1758792061408012.htm> | 一级官方 | web_search 摘要 | 《标识办法》解读；2025-09 施行 |
| 《人工智能生成合成内容标识办法》 | 一级（未取得全文 URL） | 知识 | 国家网信办等四部门 2025-03-14 发布，2025-09-01 施行；显式+隐式标识 |
| 《互联网信息服务深度合成管理规定》 | 一级（未取得全文 URL） | 知识 | 2023-01-10 施行；标识义务、不得删除/篡改标识 |
| 《生成式人工智能服务管理暂行办法》 | 一级（未取得全文 URL） | 知识 | 2023-08-15 施行 |
| EU AI Act (Regulation (EU) 2024/1689) <https://eur-lex.europa.eu/eli/reg/2024/1689/oj> | 一级官方 | 链接/知识 | 第 50 条透明度义务 2026-08-02 起适用；合成内容机器可读标记；深度伪造披露 |
| 欧盟 AI 生成内容透明度行为准则（律师解读）<https://www.lawyers.org.cn/info/8fdab6620ed845f7a58b5f10acc9d472> | 二级 | web_search 摘要 | 背景参考 |

---

## 8. 检索日志（便于复核）

本次共执行：
- `web_fetch` 一级页面：Qwen3-ASR 阿里云博客、Qwen3-ASR/ Qwen3-TTS/ Qwen3-Omni GitHub README、Qwen3-Omni LICENSE、Fun-ASR README、VibeVoice README、GLM-ASR README、CosyVoice README、GLM-TTS README、VoxCPM README、Kokoro README、LFM3-Audio/ Omni 模型卡、MiniCPM-o README、Step-Audio 2 mini 模型卡与 config、Voxtral Realtime 模型卡、Dolphin 模型卡、TeleSpeech 模型卡、IndexTTS README、Qwen3-Omni LICENSE。
- 失败/受限：`liquid.ai/blog/lfm3` 超时；`CohereLabs/cohere-transcribe-03-2026` 401（gated）；`Qwen3-Omni` HF LICENSE 404（仓库有 LICENSE）；`huggingface.co/.../LICENSE` 未取到。
- `web_search` 多轮，引擎包含 bing、keenable、exa、firecrawl、parallel、you、anysearch 等；部分引擎出现 429/超时，已用多引擎结果交叉。
- 本地快照查询：6272 条记录，按组织与关键词筛选。

**未纳入正文但值得后续关注**：腾讯 LIVoice-Simul-4B（2026-12，Apache-2.0，Qwen3-0.6B 基座，实时语音）、NVIDIA Nemotron 3.5 Transcribe 30B-A4B（2026-10）、NVIDIA Nemotron-3.5-ASR-Streaming-0.6B（2026-05）、IBM Granite Speech 5.0 2B（2026-10，Apache-2.0，有 ONNX/GGUF）、Ming-3.0-audio / Ming-3.0-tts（蚂蚁 2026）、Voxtral-4B-TTS-2603（CC-BY-NC-4.0）、NVIDIA Parakeet Realtime EOU 120M（端点检测模型）、NVIDIA Canary-Qwen-2.5B、FireRedTTS-2、Fish Audio S2、MOSS-TTS、OmniVoice 等。
