# 常见问题 FAQ

> 按“选型/训练/量化/部署/语音视觉/合规/项目”分组；回答中的数字为 2026-12-29 口径，详见对应章节与来源。

## 选型

**Q1：Qwen 和 DeepSeek 到底怎么选？**
A：端侧学生选 Qwen3.5（0.8B/2B/4B/9B，Apache-2.0，原生图/视频，256K，工具调用）；DeepSeek 官方主力 V4/V4.1 是 300B–1.6T 级 MoE，只能 API/多卡，适合当教师；端侧可直接用 DeepSeek-R1 蒸馏 1.5B–14B/32B（MIT）或 DeepSeek-OCR-2（3.39B，OCR）。详见第 01 章与模型调研。

**Q2：8GB 内存跑 Qwen3.5-4B 够吗？**
A：够，但要看量化/上下文/视觉。Q4_K_M 权重约 2.55–2.9GB（不同仓库/量化器），32K KV 约 1GiB，mmproj 约 0.34–0.63GB；加运行时约 4.5–5.5GB。关闭思考、单并发、限制图像分辨率/上下文即可。8GB 同时跑桌面+浏览器+视觉可能 OOM。

**Q3：16GB 显存能跑 27B 吗？**
A：不能。Qwen3.5-27B Q4_K_M 约 16.74GB，加 32K KV（约 2GB）、mmproj（约 0.93GB）与运行时约 20.7GB。16GB 卡选 9B Q5/Q8；24GB 卡才适合 27B Q4（32GB 更稳）。

**Q4：Qwen4-35B-A3B 只有 3B 激活，为什么 24GB 跑不了？**
A：激活参数只决定速度；权重必须常驻。Qwen4-35B-A3B 含 20B n-gram embedding + 2B MTP，总权重 56.8B，Q4 约 32–33GB；24GB 放不下。Qwen3.5-35B-A3B Q4 约 20.5GB，24GB 属于紧配（需限上下文/并发）。

**Q5：Qwen3.5-0.8B/2B 能看图/视频吗？**
A：能，Qwen3.5 全系原生图像+视频输入（以官方模型卡为准）；但 0.8B 的视觉/OCR 能力有限（MMMU 49.0 左右），复杂文档请用 OCR 专用模型或 4B+。

**Q6：Gemma 4 E2B 是 2B 模型吗？**
A：不是。E2B 有效参数 2.3B，但含逐层嵌入（PLE）总权重 5.12B，Q4 文件约 3.12GB；E4B 总权重约 8.0B，Q4 约 4.8GB。内存按总权重算。

**Q7：许可证最容易踩什么坑？**
A：① Gemma 4 已是 Apache-2.0，但 Gemma 1–3 仍是 Gemma Terms；② Qwen3.8-Flash-Next 是 Qwen Community 1.0（MAU/收入阈值、MaaS/AI 编程办公助手另授权）；③ LFM3 年收入 ≥$10M 不在授权内；④ Hunyuan 排除 EU/UK/KR 且不得用输出改进其他模型；⑤ Llama 3.2 有 7 亿 MAU/命名要求；⑥ Qwen2.5-VL-3B、Qwen2.5-Omni-3B 是研究许可；⑦ CC-BY-NC 权重不可商用；⑧ 用 DeepSeek API 生成数据还要看服务条款。

## 训练与蒸馏

**Q8：一定要做 CPT 吗？**
A：不一定。SFT 解决“行为/格式”，CPT 解决“知识/语料风格”。知识频繁更新用 RAG；只有 SFT 后仍缺领域事实、语料多且更新慢时才考虑 CPT（用 Base 模型 + 回放 + 评测）。

**Q9：Qwen3.5 能用 QLoRA 吗？**
A：能跑，但 Unsloth 官方明确不建议对 Qwen3.5 做 4-bit QLoRA（量化差异大），优先 bf16 LoRA；若必须 QLoRA，做同数据 bf16 LoRA 对照并评测；不要直接合并 4-bit 权重发布。

**Q10：LoRA rank 选多少？**
A：小数据/简单任务 8–16；数据多/差异大 32–64；想接近全参可 128–256（显存允许）。覆盖所有线性层（`all-linear`），学习率约全参的 5–10 倍；SFT 与 CPT 的 LoRA 结论不能混用。

**Q11：蒸馏一定要 DeepSeek 吗？**
A：不一定。要便宜、强推理/工具轨迹可选 DeepSeek-V4.1-Flash（MIT 权重，API 另看条款）；不能出内网/要 Apache 可选 Qwen3.5-35B-A3B、Qwen3.8-27B 或 Qwen4；多模态可选支持图像的教师。先 100–500 条对比可用率。

**Q12：教师 API 生成 1 万条数据大概多少钱？**
A：按 DeepSeek 官方 2026-12-29 定价，V4.1-Flash 峰值 $0.30 输入/$1.20 输出每百万 tokens，非峰值减半。1 万条×2k 输出≈20M 输出+5M 输入，峰值约 $25.5、非峰值约 $12.8；不含重试、拒绝采样、人工抽检。以官网价格为准。

**Q13：为什么蒸馏数据不能全用教师输出？**
A：会放大教师错误、模板/风格单一、幻觉，且可能违反教师服务条款。合成数据建议 ≤30–50%，保留 ≥30% 真实/人工数据，必须验证/去重/去污染。

**Q14：GKD 和序列级蒸馏怎么选？**
A：多数团队先做序列级（简单、跨 tokenizer、可用 API）；有验证器做拒绝采样；只有同 tokenizer、有大显存/教师服务、且序列级遇到瓶颈时才做 GKD/logit KD。

## 量化与部署

**Q15：Q4_K_M 是最优吗？**
A：不是通用最优。它是端侧常用起点；Q5_K_M/Q8_0 质量更好但更大；小模型 Q4 实际 bpw 可能 5.2–5.6；必须用领域金集 + JSON/工具 + 长上下文复测。

**Q16：为什么 4-bit 量化后文件没有小一半？**
A：embedding/lm_head/attention/视觉/MTP 常保留更高精度；官方 Qwen3.5-GPTQ-Int4 是部分量化（27B 文件约 28.16GB，接近 FP8 的 28.75GB）；小模型 embedding 占比高也会让平均位宽偏高。看真实文件大小和 `quantization_config`。

**Q17：llama.cpp、Ollama、vLLM 怎么选？**
A：单用户桌面/离线 → llama.cpp（`llama serve`/`llama-server`）或 Ollama；GUI → LM Studio；Linux + NVIDIA 多用户 → vLLM/SGLang；Apple → MLX；Intel → OpenVINO；Windows 分发 → llama.cpp sidecar/ORT。不要用 vLLM 做 Windows 桌面组件。

**Q18：Ollama 为什么回答“失忆”/不按 32K？**
A：默认上下文文档不一致（分档/4096/2048）。显式设 `OLLAMA_CONTEXT_LENGTH` 或 Modelfile `num_ctx`，用 `ollama ps` 核对；第三方 Qwen3.5 GGUF 可能因独立 mmproj 加载失败，优先官方 tag 或 llama.cpp。

**Q19：Qwen3.5 在 vLLM/llama.cpp 报未知架构？**
A：运行时太旧。Qwen3.5 需 vLLM ≥0.17.0、llama.cpp 2026-02 之后构建；MiniCPM5 需 vLLM ≥0.35.0、llama.cpp ≥b12847；Qwen4 需专用镜像/parser。升级并回归。

**Q20：量化后输出乱码/不停止？**
A：先查 KV 量化（改 `-ctk/-ctv bf16`）、chat template/EOS、上下文是否过小、mmproj 是否匹配；再考虑升级 Q5/Q8；工具调用/JSON 要单独测。

## 语音与视觉

**Q21：语音助手一定要上端到端模型吗？**
A：不。≤4GB/CPU 或需要热词、字幕、审计 → 流水线；8GB 许可允许可把 LFM3-Omni-2B 当增强档；16GB+ 再考虑 Qwen2.5-Omni/MiniCPM-o；端到端有幻觉/无时间戳/难审计问题。

**Q22：Qwen3-ASR 能在树莓派上流式吗？**
A：官方流式只支持 vLLM 后端，树莓派 CPU 不适合；选 SenseVoice/Fun-ASR-Nano GGUF/Paraformer 做 VAD 分段伪流式，或 whisper.cpp（非原生流式）。

**Q23：TTS 在 CPU 上选什么？**
A：Kokoro-82M（中文 v1.1-zh）、Piper（zh_CN-huayan）、Kitten TTS（英语，v1 Apache）、Supertonic；F5-TTS 权重 CC-BY-NC 不可商用，Piper 新版 GPL 注意。

**Q24：视频理解直接抽 2fps 就行吗？**
A：先算 token：`ceil(F/2)×ceil(H/32)×ceil(W/32)`。448²/2fps 在 224k token 下仅约 19 分钟；长视频要场景切分/低 fps/低分辨率/层次化；Qwen3.5 “2 小时”不是原生承诺。

**Q25：OCR 用 VLM 还是专用模型？**
A：高准确率文档/票据/表格优先 PP-OCRv6+PP-StructureV3、PaddleOCR-VL、MiniCPM-OCR、GLM-OCR、DeepSeek-OCR-2，再用 LLM/VLM 抽取校验；通用开放问答/语义理解用 VLM。

## 合规与项目

**Q26：本地部署是不是就不用管合规？**
A：不是。本地化降低数据上传/跨境风险，但 PIPL/DSL/网安法、生成式 AI 办法、标识办法、EU AI Act 等仍可能适用；面向公众服务还要看备案/安全评估。

**Q27：模型能商用吗？**
A：逐模型看许可证原文与业务类型/地域/收入；保留 LICENSE/NOTICE/SBOM；合成数据/蒸馏要同时核对底座、教师/API 条款。非法律意见，找法务确认。

**Q28：项目应该先做什么？**
A：先建金集 + 跑零样本基线 + 用 `memory_calc.py` 算设备账；如果直接小模型达到目标 90%，不要训练，直接做量化和交付；否则按“数据→SFT→蒸馏→量化→真机”推进。

**Q29：没有 GPU 能做什么？**
A：数据清洗/脱敏/切分、蒸馏数据生成（用 API）、评测/基准（CPU 服务）、量化（部分 CPU）、llama.cpp CPU 推理、语音/视觉小模型；训练可租云 GPU（4090/A100 等）或先用 0.8B/2B 小模型 LoRA（社区有低显存案例，但需实测）。

**Q30：自建端侧能省钱吗？**
A：按 2026-12 低价 API，纯 token 成本自建通常不划算；自建买的是隐私/离线/低延迟/数据主权/可控性。若用 API 定价高的模型、或设备利用率接近 100%，2–3 年可能回本；要做 TCO 测算（硬件+电费+运维 vs API 账单）。
