# PC 端部署专题：事实核验与计算记录（2026-12-29）

> 对应报告：`01-调研资料/04-PC端部署.md`；来源存档：`06-来源存档/sources-pc.md`。
> 核验日期：2026-12-29。证据等级：**A 官方/一级来源**；**B 本地元数据快照**；**C 第三方实测/博客**；**D 本报告估算**；**E 待核实**。
> 重要声明：本次核验为**案头研究**，未在 GPU 机器上运行推理/基准命令；本文件记录“声称—来源—等级—复核方式/备注”，供后续实机测试补充。

## 1. 模型与时间线（核对自元数据快照 S27 + 模型卡）

| ID | 事实/声称 | 值 | 来源 | 等级 | 备注 |
|---|---|---|---|---|---|
| F01 | Qwen3.5 系列发布时间 | 397B-A17B 2026-02-16；35B-A3B/27B/122B-A10B 2026-02-24；9B 2026-02-27；4B 2026-02-27；2B/0.8B 2026-02-28 | 元数据快照（createdAt） | B | 与模型卡/背景一致 |
| F02 | Qwen3.5 许可证 | Apache-2.0 | 模型卡 + 元数据 | A/B | 0.8B/2B/4B/9B/27B/35B-A3B 均确认 |
| F03 | Qwen3.5 架构 | Gated DeltaNet + Gated Attention 交替（每 4 层 1 层全注意力）；35B-A3B 为稀疏 MoE（256 专家，8+1 激活） | Qwen3.5-9B/35B-A3B 模型卡 | A | 9B：32 层、16 Q/4 KV、head_dim 256；35B-A3B：40 层、16 Q/2 KV、3B 激活 |
| F04 | Qwen3.5 原生上下文 | 262,144 tokens；可扩展到 1,010,000（YaRN） | 9B/35B-A3B 模型卡 | A | 需要 `rope_parameters` 覆盖；长上下文会增 KV/TTFT |
| F05 | Qwen3.5 默认行为 | 默认 thinking；官方不支持 Qwen3 的 `/think`、`/nothink`；用 `chat_template_kwargs.enable_thinking=false` 关闭 | 9B 模型卡 | A | 客户端/运行时需适配 |
| F06 | Qwen3.5 多模态 | 原生 image-text-to-text，支持图像、视频输入 | 模型卡 + 元数据 tags | A | 具体运行时支持以版本为准；llama.cpp 需 mmproj |
| F07 | Qwen3.6 系列 | 27B（2026-04-21）、35B-A3B（2026-04-15）；Apache-2.0 | 元数据 + vLLM 配方 | B/A | 27B 为 27B dense、262K、GDN 混合、MTP |
| F08 | Qwen3.8 系列 | 27B（2026-08-05）、Flash-Next（2026-08-24）、2.4T-A95B（2026-08-08）；27B Apache-2.0；Flash-Next-FP8 `license:other` | 元数据 + 27B 模型卡 | B/A | Flash-Next 商用许可需单独核对 |
| F09 | Qwen3.8-27B 架构 | 27B dense；64 层；16 层全注意力（每 4 层 1 层）；4 KV 头、head_dim 256；262K 原生、可扩 1M | 模型卡 + vLLM 配方 | A | 与 27B Qwen3.5 的 KV 计算一致 |
| F10 | Qwen3.8-27B 思考控制 | `reasoning_effort` 支持 xhigh（默认）/medium/low；`preserve_thinking` 默认开 | 模型卡/vLLM 配方 | A | 与 Qwen3.5 的 enable_thinking 不同 |
| F11 | Qwen4-35B-A3B 发布 | 2026-12-03；Apache-2.0 | 元数据 + 模型卡 + HF 博客 | A/B | — |
| F12 | Qwen4 参数量 | 模型卡：35B 总参、3B 激活 + 20B n-gram embedding + 2B MTP；HF 博客：~35B 主参、~3.8B 激活、~20.5B PLE、~56B 总参；GGUF 仓库标 56B；元数据标 57B | 模型卡 + HF 博客 + 仓库 | A（口径不一致） | 报告并列，未擅自统一 |
| F13 | Qwen4 架构 | GDN + QSA（每 4 层 1 层 QSA）；40 层；2 KV 头、head_dim 256；QSA indexer：4 Q 头/1 共享 K 头、head_dim 128、预算 512 blocks / 2048 tokens | HF 博客 + 模型卡 | A | QSA 仍需存全量 K/V（压缩/索引） |
| F14 | Qwen4 上下文 | 1,048,576 原生 | 模型卡 + HF 博客 | A | — |
| F15 | Qwen4 推理控制 | `reasoning_effort` 默认 high；支持 xhigh/high/low/off；`enable_thinking=false` 等价 off；`preserve_thinking` 默认开 | 模型卡 | A | vLLM/SGLang 需 qwen4 parser |
| F16 | Qwen4 本地推理支持 | day-0：transformers、llama.cpp/Llama App、vLLM、SGLang、MLX（oMLX/mlx-vlm）；Ollama 库有 qwen4 | HF 博客 + 模型卡 + Ollama | A | vLLM 用 `vllm/vllm-openai:qwen4` 镜像（发布时）；llama.cpp MTP `--spec-type draft-mtp --spec-draft-n-max 3` |
| F17 | Qwen4 1M 上下文在 vLLM 的基准 | 1×H200 141GB、BF16、MTP 2、kv nvfp4：单请求 ~330 tok/s、TTFT ~90ms、64 并发 ~2660 tok/s；SGLang ~260/~80ms/~2180 | HF 博客（官方/合作） | A | 生产级硬件；PC 不可直接类比 |
| F18 | Qwen4 tokenizer 注意 | 参考 tokenizer 依赖 tiktoken，需 trust_remote_code；Jinja 兼容模板 token ID 可能不同 | 模型卡 | A | 旧 KV 前缀不可复用 |
| F19 | MiniCPM5-15B-A2.5B | 2026-11-18；15B 总参/2.5B 激活；28 层；160 专家（16 routed+1 shared）；2 KV 头、head_dim 128；524,288 上下文；Apache-2.0 | 模型卡 + 元数据 | A/B | — |
| F20 | MiniCPM5 运行时要求 | vLLM ≥0.35.0；SGLang 需含 PR #52071/#52072 的 main；llama.cpp ≥b12847；Transformers ≥5.25.0；MLX 4bit for MLX-VLM；GPTQ/LiteRT 版本 | 模型卡 | A | llama.cpp 官方建议 `--min-p 0` |
| F21 | MiniCPM5 移动端速度 | iPhone 18 Pro Max：无内存约束 52 tok/s；约 3GB 内存 30 tok/s | 模型卡（厂商自报） | A（自报） | 仅移动端参考，非 PC 数据 |
| F22 | Gemma 4 许可证/量化 | Apache-2.0；QAT q4_0 GGUF（E2B/E4B/12B/26B-A4B/31B） | 元数据 + HF 仓库 | B/A | 4bit QAT 通常优于普通 PTQ |
| F23 | DeepSeek-R1-Distill 许可证 | MIT | 共享背景 + 元数据 | A/B | 1.5B–70B；PC 关注 7B/8B/14B |

## 2. 文件大小、量化与 KV 账单

| ID | 事实/声称 | 值 | 来源 | 等级 | 备注 |
|---|---|---|---|---|---|
| F24 | Qwen3.5-2B 文件 | Q4_K_M 1.281GB；Q8_0 2.012GB；BF16 3.776GB；mmproj BF16 0.671GB | unsloth 仓库（HF API tree） | A | 精确字节数见 sources-pc.md |
| F25 | Qwen3.5-4B 文件 | Q4_K_M 3.032GB；Q8_0 4.482GB；BF16 8.424GB；mmproj Q8_0 0.367GB/BF16 0.676GB；MTP Q4_0 0.436GB | ggml-org 仓库（HF API tree） | A | — |
| F26 | Qwen3.5-9B 文件 | gguf/Qwen3.5-9B-GGUF：Q2_K 4.32；Q3_K_M 5.18；Q4_K_M 6.17；Q5_K_M 7.11；Q6_K 7.96；Q8_0 9.8GB；mmproj-qwen3.5-9b-BF16 0.922GB。unsloth：Q4_K_M 5.680GB、Q5_K_M 6.578GB、Q8_0 9.528GB、UD-Q4_K_XL 5.966GB、mmproj-BF16 0.922GB | HF API tree（gguf 与 unsloth 两仓库） | A | 不同量化发布者文件大小不同（校准/量化差异）；命令与大小需对应仓库 |
| F27 | Qwen3.5-27B 文件 | Q3_K_M 13.505；Q4_K_M 16.741；Q5_K_M 19.609；Q6_K 22.454；Q8_0 28.596GB；mmproj BF16 0.931GB；UD-Q4_K_XL 17.621GB | unsloth 仓库（HF API tree） | A | Q4_K_M 16.74GB 是“16GB 显存放不下 27B Q4”的直接证据 |
| F28 | Qwen3.5-35B-A3B 文件 | Q4_K_M 22.016；Q5_K_M 26.250；Q6_K 28.853；Q8_0 36.903GB；mmproj BF16 0.903GB | unsloth 仓库 | A | 24GB 卡 Q4 紧配 |
| F29 | Qwen4-35B-A3B 文件 | Q2_K 27.865；Q4_K_M 32.898；Q8_0 49.004GB；mmproj Q8 0.614GB；MTP Q4_0 1.087GB/Q8 2.007GB | ggml-org 仓库（HF API tree） | A | 32GB 卡/统一内存放不下 Q4（加 KV/mmproj） |
| F30 | MiniCPM5-15B-A2.5B 文件 | Q4_K_M 9.116GB；Q8_0 15.972GB；BF16 30.028GB | openbmb 仓库 | A | — |
| F31 | Qwen3.5-2B KV/token | 12 KiB（BF16），32K=384MiB，128K=1.5GiB，262K=3GiB | 本报告按 config.json 计算 | D | 公式：2×2×256×2×6；未计对齐/线性状态 |
| F32 | Qwen3.5-4B/9B KV/token | 32 KiB（BF16），32K=1GiB，128K=4GiB，262K=8GiB | 按模型卡/config 计算 | D | 2×4×256×2×8 |
| F33 | Qwen3.5-27B / 3.6-27B / 3.8-27B KV/token | 64 KiB（BF16），32K=2GiB，128K=8GiB，262K=16GiB | 模型卡/config 计算 | D | 2×4×256×2×16 |
| F34 | Qwen3.5-35B-A3B KV/token | 20 KiB（BF16），32K=640MiB，128K=2.5GiB，262K=5GiB | 模型卡计算 | D | 2×2×256×2×10 |
| F35 | Qwen4 KV/token | 约 20–23 KiB（BF16；含 indexer 约 2.5KiB 估算），1M 约 22GiB | 模型卡/HF 博客 + 估算 | D | indexer 缓存实现细节未确认 |
| F36 | MiniCPM5 KV/token | 28 KiB（BF16），32K=875MiB，512K=14GiB | 模型卡计算 | D | 28 层 × 2×2×128×2 |
| F37 | KV q8_0 效果 | 约为 BF16 的 1/2；q4_0 约 1/4 | llama.cpp 参数语义 + Ollama FAQ | A/D | 质量影响需实测；Ollama FAQ 提示高 GQA 模型 q4_0 风险 |
| F38 | 9B Q4_K_M 显存预算 | 6.17 + KV 32K(q8≈0.5) + mmproj≈0.9 + 运行时 1–1.5 ≈ 8.6–9.1GB | 本报告估算 | D | 16GB 卡宽裕；12GB 卡可行；8GB 卡紧 |
| F39 | 27B Q4_K_M 显存预算 | 16.74 + KV 32K(2) + mmproj 0.93 + 运行时 1–1.5 ≈ 20.7–21.2GB | 本报告估算 | D | 需要 24GB 卡；16GB 不可能 |
| F40 | 35B-A3B Q4_K_M 显存预算 | 22.02 + KV 32K(0.625) + mmproj 0.9 + 运行时 1–1.5 ≈ 24.5–25GB | 本报告估算 | D | 24GB 卡偏紧，32GB 舒适 |
| F41 | Qwen4 Q4_K_M 显存预算 | 32.90 + KV 32K(≈0.7) + mmproj 0.61 + MTP 1.09 + 运行时 1 ≈ 36.3GB | 本报告估算 | D | 48GB+ 可；64GB 舒适；1M 上下文 KV≈22GB |
| F42 | CPU decode 估算 | DDR5-5600 双通道 89.6GB/s：2B Q4 约 15–30 tok/s、4B Q4 约 8–15 tok/s、9B Q4 约 4–8 tok/s；DDR4-3200 约减半 | 带宽模型 | D | 需实测；受线程/后台/量化影响 ±50% |

## 3. 运行时事实

| ID | 事实/声称 | 值 | 来源 | 等级 | 备注 |
|---|---|---|---|---|---|
| F43 | llama.cpp 统一 CLI/默认端口 | `llama serve`、`llama cli`、`llama service`；默认监听 127.0.0.1:9931；`llama-server` 仍存在 | llama.app docs + server README | A | 旧教程的 8080 不再是默认 |
| F44 | `llama serve` 关键参数 | `-c`、`-ngl auto/all`、`-fa on/off/auto`、`-ctk/-ctv` 多类型、`-np`、`-cb`（默认开）、`--jinja`（默认开）、`--fit on`（默认）、`--reasoning-format none/deepseek/deepseek-legacy`（默认 auto）、`--reasoning-budget`、`-cmoe/-ncmoe`、`--moe-cache-fit`、`--mmproj`、`--embedding`、`--rerank`、`--api-key`、`--offline`、`--metrics`、`--log-jsonl`、`--sleep-idle-seconds`、`--spec-type draft-mtp` | server README（2026-12 访问） | A | 参数以当前 `--help` 为准 |
| F45 | `-hf` 自动 mmproj | 是（`--mmproj-auto` 默认启用；可 `--no-mmproj`） | server README | A | 离线仍需手动 `-mm` |
| F46 | llama.cpp 多模态/旧工具名 | 多模态子系统在 tools/mtmd；`llama-mtmd-cli` 仍是传统命令行工具；`llama serve`/`cli` 支持直接图像/音频 | server README + llama.app docs | A | 报告避免断言精确旧二进制名，注明“以当前构建为准” |
| F47 | llama.cpp 嵌入/重排 | `--embedding` → `/v1/embeddings`；`--rerank` → `/v1/rerank`；`--pooling rank` | llama.app docs | A | 示例 Qwen3-reranker-0.6B Q8 |
| F48 | Ollama 默认上下文（三处不一致） | Context length 页：<24GiB 4K/24–48GiB 32K/≥48GiB 256K；FAQ：默认 4096；Modelfile：num_ctx 默认 2048 | S13/S14/S15 | A | 2026-02 提交 0334ffa 引入分档，文档未同步；实际以安装版本为准 |
| F49 | Ollama 环境变量 | `OLLAMA_CONTEXT_LENGTH`、`OLLAMA_KEEP_ALIVE`（默认 5 分钟）、`OLLAMA_NUM_PARALLEL`（非 MLX 默认 1）、`OLLAMA_MAX_LOADED_MODELS`（3×GPU 或 3）、`OLLAMA_MAX_QUEUE`（512）、`OLLAMA_FLASH_ATTENTION`、`OLLAMA_KV_CACHE_TYPE`（f16/q8_0/q4_0）、`OLLAMA_NO_CLOUD`、`OLLAMA_MODELS`、`OLLAMA_HOST`、`OLLAMA_ORIGINS` | S13/S15 | A | 并发会使上下文内存按倍数增加 |
| F50 | Ollama 隐私 | 本地模型不发送 prompt；云模型会处理；`OLLAMA_NO_CLOUD=1` 或 `disable_ollama_cloud` 关闭云 | S13 | A | 应用自动更新仍需注意出网 |
| F51 | Ollama 模型库 Qwen3.5 大小 | 0.8b 1.2–1.3GB；2b 2.7–3.1GB；4b 3.3–4.0GB；9b 6.6–7.6GB；27b 17–20GB；35b 22GB；122b 81GB；9b-mlx 8.9GB；27b-mlx 20GB | S12 | A | 含视觉/量化，具体文件构成以模型库为准 |
| F52 | Ollama GPU 要求 | NVIDIA compute 5.0+、驱动 550+（5.0–6.2 需 570+）；AMD Linux ROCm 7；Windows ROCm 仅 RX 7000/PRO W7000（列表不含 RX 9000）；Vulkan 默认启用；Apple Metal | S20 | A | 报告 2.3 的 AMD Windows 说明基于此 |
| F53 | LM Studio 服务器 | Developer 标签或 `lms server start`；OpenAI/Anthropic/REST 兼容；Structured Output/Tool Use/MCP via API/headless；默认端口页面未确认 | S7 | A（除端口） | 报告写“默认 1234，以当前版本为准” |
| F54 | vLLM Qwen3.5 门槛 | ≥0.17.0；Qwen3.5-9B BF16 单卡 24GB（RTX 4090/L4/A10G/H100）或 Arc Pro B60/B70 | S8 | A | 发布初期模型卡要求 main/nightly |
| F55 | vLLM Qwen3.6 门槛/硬件 | ≥0.17.0；NVFP4 ≥0.28.0；BF16 1×H200/2×H100；FP8 单 40GB；Int4 单 24GB；NVFP4 单 Blackwell；MI300X 单卡 BF16 | S22 | A | Prefix Caching (Mamba) 实验性 |
| F56 | vLLM Qwen3.8 门槛/硬件 | ≥0.17.0；transformers ≥5.8.0；2×RTX 5090 NVFP4 验证；单 5090 32GB NVFP4 需 `--enforce-eager`（32K）；262K 下 KV 池 377K–920K tokens（TP2） | S23 | A | 数据随精度/构建变化 |
| F57 | vLLM Qwen4 配方 | 发布时 `vllm/vllm-openai:qwen4`；`--trust-remote-code --max-model-len auto --kv-cache-dtype nvfp4 --attention-config.indexer_kv_dtype fp8 --enable-auto-tool-choice --tool-call-parser qwen4 --reasoning-parser qwen4 --speculative-config '{"method":"mtp","num_speculative_tokens":2,"index_share_for_mtp_iteration":true}'`；1×H200 基准 | HF 博客 + 模型卡 | A | 主干稳定版是否已合并 qwen4 未核实 |
| F58 | SGLang | RadixAttention 前缀复用；Qwen3.5 需主分支（发布时）；Qwen4 用 `lmsysorg/sglang:qwen4` + QSA 专用参数；Qwen3.5 配方 `--reasoning-parser qwen3 --tool-call-parser qwen3_coder` | 模型卡 + HF 博客 | A | — |
| F59 | MLX-LM | `mlx_lm.server` OpenAI 兼容（默认 8080，以版本为准），官方明确非生产级安全；MLX 4bit 量化 | S26 + 第三方指南 | A/D | 端口来自第三方指南，未在 SERVER.md 正文确认 |
| F60 | Windows ML | 2025-09-23 GA；基于 ONNX Runtime；Windows 管理 EP，可在 NPU/GPU/CPU 运行 | S24/S25 | A | 模型转换/覆盖范围需查支持列表 |
| F61 | OpenVINO | GenAI/Optimum Intel/OVMS 三条路径；NNCF 4/8bit 压缩；NPU 支持；OVMS OpenAI 兼容端点 | S16 | A | Qwen3.5/3.8/4 具体支持未核实 |
| F62 | ONNX Runtime GenAI | C++/C#/Python; EP 可选 CUDA/DirectML/OpenVINO/QNN/CPU | S47 | A（仓库自述） | EP 支持矩阵未逐一核对 |
| F63 | 结构化输出 | llama.cpp GBNF/JSON Schema（`-j`、`--grammar`）；Ollama `format`；vLLM guided decoding/response_format；SGLang json_schema/regex/ebnf；Outlines/XGrammar | S1/S13/S42/S43 | A | vLLM/SGLang 参数名随版本变化，未固定 |
| F64 | 工具调用解析器 | Qwen3.5/3.6/3.8：`qwen3_coder`；Qwen4：`qwen4`；MiniCPM5：`minicpm5`；推理：`qwen3`/`qwen4`/`deepseek_r1`（DeepSeek） | S3/S5/S8/S17/S22 | A | 具体以版本 parser 列表为准 |

## 4. 性能数字（第三方，均带条件）

| ID | 数据 | 条件 | 来源 | 等级 |
|---|---|---|---|---|
| F65 | Qwen3.5-9B Q4_K_M：约 140 tok/s、TTFT 68.8ms、8K 峰值 5.6GiB | RTX 4090，llama.cpp，batch 1，512 prompt/256 gen | S34 | C |
| F66 | Qwen3.5-9B Q8_0：95.1 tok/s、pp512 9850、16K 占 10.1/23.0GB | RTX 4090，llama.cpp CUDA | S35 | C |
| F67 | Qwen3.5-9B Q4_K_M：pp512 1828.82、tg128 37.73 | RTX 4060，llama-bench `-ngl 99 -p 512 -n 128` | S38 | C |
| F68 | Qwen3.5-9B Q4_K_M + MTP：基线 ~72 tok/s、MTP ~80–90 tok/s | RX 7800 XT 16GB，Vulkan，Fedora | S39 | C |
| F69 | Qwen3.5-9B：1K PP 866.5/TG 51.0/9.9GB；16K PP 662.2/TG 46.6/TTFT 24,743ms/11.0GB | M4 Max 40c/128GB，oMLX v0.5.1 | S36 | C |
| F70 | Qwen3.5-27B Q4_K_M：pp1024 1515.83、tg400 30.09；MTP ~1.7×；Windows/Ollama 慢 1.5–1.6× | RTX 5090 sm_120，Linux 原生，llama.cpp | S37 | C |
| F71 | Qwen3.6-27B MI300X 单流：200/2K/12K/32K prompt 下 67/67/65/62；+MTP 139/176/168/157；真实编码 27/68/161 | 1×MI300X 192GB，BF16，vLLM ROCm 0.31.0，`ROCM_AITER_FA` | S22 | C（配方引用） |
| F72 | Qwen3.8-27B 2×RTX 5090 NVFP4：每卡权重 10.64–14.28GiB；KV 池 377K–920K；MTP 接受率 0.77–0.90 | vLLM 0.26.1rc，TP2，262K | S23 | C（配方引用） |
| F73 | Qwen4 H200 单请求 ~330 tok/s、TTFT ~90ms、64 并发 ~2660 tok/s | 1×H200 141GB，BF16，MTP2，kv nvfp4 | S4/S21 | A（官方/合作） |
| F74 | MiniCPM5 iPhone：52 tok/s（无约束）/30 tok/s（3GB 内存） | iPhone 18 Pro Max | S17（厂商自报） | A（自报） |
| F75 | Qwen4 MTP：M5 上 Q4 生成 +22% | llama.cpp，`--spec-draft-n-max 3` | S4 | A（官方博客） |

**可比性提醒**：F65–F72 的硬件、运行时、量化、prompt/gen 长度、KV 类型、MTP 开关均不同；报告只做“量级/条件示例”，不做排名。F71 的合成重复提示会夸大 MTP 收益，配方本身已提示用真实编码请求对照。

## 5. 计算复核（可复现）

### 5.1 KV cache 公式

`每 token KV 字节 = 2 × n_kv_heads × head_dim × dtype_bytes × n_full_attention_layers`

| 模型 | 代入 | 结果 |
|---|---|---|
| Qwen3.5-2B | 2×2×256×2×6 | 12,288 B = 12 KiB |
| Qwen3.5-4B/9B | 2×4×256×2×8 | 32,768 B = 32 KiB |
| Qwen3.5-27B / 3.6-27B / 3.8-27B | 2×4×256×2×16 | 65,536 B = 64 KiB |
| Qwen3.5-35B-A3B | 2×2×256×2×10 | 20,480 B = 20 KiB |
| Qwen4-35B-A3B | 2×2×256×2×10 + indexer(≈1×128×2×10) | 20,480 + 2,560 = 23,040 B ≈ 22.5 KiB |
| MiniCPM5-15B-A2.5B | 2×2×128×2×28 | 28,672 B = 28 KiB |

上下文换算：32K=32,768 token；128K=131,072；262K=268,435（模型卡标 262,144，按 262,144 计算）；1M=1,048,576。校验：
- 64 KiB × 262,144 = 16 GiB（精确）；32 KiB × 262,144 = 8 GiB；20 KiB × 268,435 ≈ 5.12 GiB；12 KiB × 262,144 = 3 GiB；28 KiB × 524,288 = 14 GiB（MiniCPM5 512K）。✅
- Qwen4 1M：23,040 B × 1,048,576 ≈ 22.5 GiB。✅
- 说明：实际还会加对齐、CUDA workspace、计算缓冲、视觉编码器峰值、草稿模型 KV；**估算值低于实际占用**。

### 5.2 权重 + KV + 运行时预算（估算）

| 场景 | 权重 | KV（上下文） | mmproj/MTP | 运行时/CUDA/缓冲 | 合计（估） | 结论 |
|---|---|---|---|---|---|---|
| 9B Q4_K_M，32K，KV q8_0 | 6.17 | 0.5 | 0.9 | 1.0–1.5 | 8.6–9.1GB | 12GB 卡可；16GB 宽裕 |
| 9B Q8_0，32K，KV q8_0 | 9.8 | 0.5 | 0.9 | 1.0–1.5 | 12.2–12.7GB | 16GB 可，留桌面余量 |
| 27B Q4_K_M，32K，KV BF16 | 16.74 | 2.0 | 0.93 | 1.0–1.5 | 20.7–21.2GB | 24GB 卡可，16GB 不可 |
| 35B-A3B Q4_K_M，32K，KV BF16 | 22.02 | 0.625 | 0.9 | 1.0–1.5 | 24.5–25.0GB | 24GB 偏紧，32GB 舒适 |
| Qwen4 Q4_K_M，32K，KV BF16 | 32.90 | 0.7 | 0.61+1.09 | 1.0–1.5 | 36.3–36.8GB | 48GB+ 可；64GB 舒适 |
| MiniCPM5 Q4_K_M，32K，KV BF16 | 9.12 | 0.875 | — | 1.0–1.5 | 11.0–11.5GB | 12GB/16GB 卡可 |
| 9B Q4_K_M，262K，KV BF16 | 6.17 | 8.0 | 0.9 | 1.0–1.5 | 16.1–16.6GB | 16GB 卡放不下；24GB 可 |

> 表中“运行时/CUDA/缓冲”是工程经验值，不是官方保证；Windows 桌面显示占用（约 0.5–1.5GB）另计。macOS 统一内存还要给系统留 6–10GB。

### 5.3 带宽模型复核（示例）

- RTX 4090：HBM 带宽 1008GB/s；Qwen3.5-9B Q4_K_M 6.17GB → 理论上限 1008/6.17 ≈ 163 tok/s；第三方 140 tok/s ≈ 86%，量级一致。✅
- RTX 4060：272GB/s → 272/6.17 ≈ 44 tok/s；第三方 37.7 ≈ 86%。✅
- RTX 5090：1792GB/s；27B Q4_K_M 16.74GB → 上限 ≈107 tok/s；第三方 30 tok/s（未开 MTP）≈ 28%，说明该模型在 llama.cpp 上并非纯带宽受限（GDN/量化/内核开销），不能按稠密 7B 经验预测。MTP 后约 51 tok/s（30×1.7），仍低于上限。
- DDR5-5600 双通道 89.6GB/s：9B Q4 理论上限 14.5 tok/s，实际 4–8（效率 30–55%）；4B Q4 理论上限 29.6 tok/s，实际 8–15（效率 27–50%）。笔记本单通道/后台会再降。均属 D 级估算。

## 6. 未执行/未核实清单

1. **未执行任何命令**：本机无目标 GPU/驱动；第 4、9 节命令为文档整理，需在 Windows+NVIDIA、Linux+NVIDIA、Apple 三套环境实测。
2. **未实测**：所有 tok/s、TTFT、显存峰值、并发数据（除标注第三方的引用）。
3. **未核实**：Qwen3.6 的 Ollama tag/GGUF 最低构建号/MLX 支持；Qwen3.8 的 Ollama tag/MLX 权重；Qwen3.8-Flash-Next 的具体许可条款；Qwen4 官方稳定版 vLLM 是否已合并（仅确认发布时 qwen4 镜像）。
4. **未核实**：ExLlamaV2/V3 对 Qwen3.5/3.6/3.8/4 的支持；TensorRT-LLM 对上述模型及 Windows 的支持；OpenVINO/ORT GenAI/Windows ML 对上述模型 INT4/NPU 的支持；LM Studio 精确默认端口与 EULA；Open WebUI 许可证细节与遥测变量名。
5. **未核实**：2026 年新硬件完整规格（RTX 50 Super/RTX 60、RX 9000 刷新、Panther Lake、Snapdragon X2、M5 Pro/Max）；Apple M5 的 153GB/s 为 Apple 规格页数据，本快照未逐字摘录（来源 S52 为新闻稿）。
6. **存疑**：Qwen4 参数量口径（3B vs 3.8B 激活；56B vs 57B 总参）；Qwen3.8-Flash-Next 许可证；Ollama 三处默认上下文冲突的最终行为；Qwen4 的 indexer KV 精确实现与缓存大小（本文按 1 共享 K 头估算 2.5KiB/token）。
7. **文档级问题**：报告 3.2/4.2.1 原引用 S16（OpenVINO）说明 llama.cpp 安装，已修正为 S11；TL;DR #5 的上下文引用已由 S12 修正为 S15。若后续编辑，请复核编号。

## 7. 复核方式建议（下一步）

| 待验证项 | 方法 | 预期产出 |
|---|---|---|
| 9B Q4/Q5/Q8 在 16GB 卡的显存/速度 | llama-bench `-p 512 -n 128` + `nvidia-smi`；固定上下文 8K/32K | 形成本机实测表，替换 D 级估算 |
| 27B Q4 在 24GB 卡的最低上下文 | `-c 8192/16384/32768`，观察 OOM | 确认 24GB 卡可用上下文 |
| Qwen3.5-9B Q4 vs Q8 质量 | 业务评测集（JSON 抽取、工具调用、中文问答），固定采样参数 | 质量/延迟曲线 |
| Ollama 默认上下文 | 安装当前版本，`ollama ps` 观察不设 num_ctx 时的 CONTEXT | 确认 FAQ/Context length 哪个为准 |
| Windows vs WSL2 vs Linux 吞吐 | 同一模型/量化/参数，三环境跑 llama-bench 与 vLLM bench | 量化平台损耗 |
| Mac 27B 4bit | M4 Pro/Max 实测 TG/TTFT/内存压力 | 验证 32GB 是否够 |
| Intel NPU/OpenVINO | OpenVINO 2026 + Qwen3.5-2B/4B INT4，`device="NPU"` | 确认支持与速度 |
| 离线/隐私 | 断网 + 防火墙抓包，检查 Ollama/llama.cpp/LM Studio/router 出站 | 确认 `OLLAMA_NO_CLOUD`/`--offline` 效果 |
| 许可 | 逐模型下载 LICENSE，核对 `license:other`（Qwen3.8-Flash-Next）与 Gemma 4 条款 | 合规清单 |
