# sources-compression.md — “模型压缩、量化与推理加速”来源存档

> 专题：03-量化压缩与加速
> 访问日期：**2026-12-29**（所有链接均在该日访问；论文以 arXiv/会议页面为准）
> 配套正文：`01-调研资料/03-量化压缩与加速.md`
> 配套事实记录：`05-验证与记录/facts-compression.md`

## 0. 使用说明

- **类型**：【官方】模型卡/官方文档/官方仓库/官方博客；【论文】arXiv/会议论文；【实测】第三方在明确条件下的测量；【数据】通过官方 API 读取的文件大小/参数计数。
- 正文中的关键数字均在此登记来源；正文/事实记录中标注“估算”的，均给出公式与假设。
- 搜索结果摘要只用于发现线索，**未作为关键事实的唯一依据**；关键事实以官方页面/论文原文为准。
- 对第三方解读站点（如 `deepseek.ai` 的独立指南）只作背景，不作为 DeepSeek 官方口径；DSpark 以 arXiv 2607.05147 与 vLLM/llama.cpp/MiniCPM5 官方文档为准。
- 少数“背景/引用”条目（官方博客、技术报告、Unsloth 基准页、第三方解读）未逐页打开，仅由模型卡/官方页面间接引用；正文未以其作为关键数字的唯一依据，已在事实记录中标注。

---

## 1. 官方模型卡、配置与仓库

| ID | 来源 | URL | 类型 | 用途 |
|---|---|---|---|---|
| S1 | Qwen/Qwen3.5-0.8B 模型卡 | https://huggingface.co/Qwen/Qwen3.5-0.8B | 官方 | 架构、Gated DeltaNet、MTP、262K 上下文、vLLM/SGLang 命令、基准 |
| S2 | Qwen3.5-0.8B config.json（本地快照亦存于 `06-来源存档/snapshots/Qwen__Qwen3.5-0.8B/`） | https://huggingface.co/Qwen/Qwen3.5-0.8B/raw/main/config.json | 官方 | 层数/全注意力层数/KV 头/头维/线性注意力参数、视觉编码器、MTP |
| S3 | Qwen3.5-2B config.json | https://huggingface.co/Qwen/Qwen3.5-2B/raw/main/config.json | 官方 | 同上 |
| S4 | Qwen3.5-4B config.json | https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/config.json | 官方 | 同上 |
| S5 | Qwen3.5-9B config.json | https://huggingface.co/Qwen/Qwen3.5-9B/raw/main/config.json | 官方 | 同上 |
| S6 | Qwen3.5-27B config.json | https://huggingface.co/Qwen/Qwen3.5-27B/raw/main/config.json | 官方 | 同上 |
| S7 | Qwen3.5-35B-A3B config.json | https://huggingface.co/Qwen/Qwen3.5-35B-A3B/raw/main/config.json | 官方 | MoE 专家数/top-k/shared expert/线性注意力 |
| S8 | Qwen3.6-27B config.json | https://huggingface.co/Qwen/Qwen3.6-27B/raw/main/config.json | 官方 | 确认与 Qwen3.5-27B 同架构 |
| S9 | Qwen3.8-27B config.json | https://huggingface.co/Qwen/Qwen3.8-27B/raw/main/config.json | 官方 | 同上 |
| S10 | Qwen3.5-27B-GPTQ-Int4 config.json | https://huggingface.co/Qwen/Qwen3.5-27B-GPTQ-Int4/raw/main/config.json | 官方 | `quantization_config`：bits=4/group=128、sym、dynamic 排除项 |
| S11 | Qwen3.5-35B-A3B-GPTQ-Int4 config.json | https://huggingface.co/Qwen/Qwen3.5-35B-A3B-GPTQ-Int4/raw/main/config.json | 官方 | 同上（仅路由专家被量化） |
| S12 | Qwen/Qwen3.5-27B-GPTQ-Int4 仓库 | https://huggingface.co/Qwen/Qwen3.5-27B-GPTQ-Int4 | 官方 | 文件总大小 28.16 GB（26.23 GiB） |
| S13 | Qwen/Qwen3.5-35B-A3B-GPTQ-Int4 仓库 | https://huggingface.co/Qwen/Qwen3.5-35B-A3B-GPTQ-Int4 | 官方 | 文件总大小 22.74 GB（21.18 GiB） |
| S14 | Qwen/Qwen3.5-27B-FP8 仓库 | https://huggingface.co/Qwen/Qwen3.5-27B-FP8 | 官方 | 文件总大小 28.75 GB（26.78 GiB） |
| S15 | Qwen/Qwen3.5-35B-A3B-FP8 仓库 | https://huggingface.co/Qwen/Qwen3.5-35B-A3B-FP8 | 官方 | 文件总大小 34.89 GB（32.49 GiB） |
| S16 | Qwen3.5 官方博客 | https://qwen.ai/blog?id=qwen3.5 | 官方 | 家族定位/发布背景 |
| S17 | Qwen/Qwen3.5-0.8B-GGUF（Unsloth） | https://huggingface.co/unsloth/Qwen3.5-0.8B-GGUF | 数据 | Q4_K_M/Q3_K_M/Q8_0/UD-Q2_K_XL/mmproj 文件大小 |
| S18 | Qwen/Qwen3.5-2B-GGUF（Unsloth） | https://huggingface.co/unsloth/Qwen3.5-2B-GGUF | 数据 | 同上 |
| S19 | Qwen/Qwen3.5-4B-GGUF（Unsloth） | https://huggingface.co/unsloth/Qwen3.5-4B-GGUF | 数据 | 同上 |
| S20 | Qwen/Qwen3.5-9B-GGUF（Unsloth） | https://huggingface.co/unsloth/Qwen3.5-9B-GGUF | 数据 | 同上 |
| S21 | Qwen/Qwen3.5-27B-GGUF（Unsloth） | https://huggingface.co/unsloth/Qwen3.5-27B-GGUF | 数据 | 同上 |
| S22 | Qwen/Qwen3.5-35B-A3B-GGUF（Unsloth） | https://huggingface.co/unsloth/Qwen3.5-35B-A3B-GGUF | 数据 | 同上 + MXFP4_MOE |
| S23 | Qwen/Qwen3.6-27B-GGUF（Unsloth） | https://huggingface.co/unsloth/Qwen3.6-27B-GGUF | 数据 | Q3/Q4/Q8/UD-Q2 文件大小 |
| S24 | Qwen/Qwen3.8-27B-GGUF（Unsloth） | https://huggingface.co/unsloth/Qwen3.8-27B-GGUF | 数据 | UD-Q4_K_M/UD-Q3_K_XL/UD-Q2_K_XL/Q8 文件大小 |
| S25 | DeepSeek-R1-Distill-Qwen-1.5B-GGUF（bartowski） | https://huggingface.co/bartowski/DeepSeek-R1-Distill-Qwen-1.5B-GGUF | 数据 | F16/Q8/Q4/Q3/Q2 文件大小 |
| S26 | DeepSeek-R1-Distill-Qwen-7B-GGUF（bartowski） | https://huggingface.co/bartowski/DeepSeek-R1-Distill-Qwen-7B-GGUF | 数据 | 同上 |
| S27 | DeepSeek-R1-Distill-Llama-8B-GGUF（bartowski） | https://huggingface.co/bartowski/DeepSeek-R1-Distill-Llama-8B-GGUF | 数据 | 同上 |
| S28 | DeepSeek-R1-Distill-Qwen-14B-GGUF（bartowski） | https://huggingface.co/bartowski/DeepSeek-R1-Distill-Qwen-14B-GGUF | 数据 | 同上 |
| S29 | DeepSeek-R1-Distill 四个 config.json | https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B/raw/main/config.json（及 7B/8B/14B 对应路径） | 官方 | 层数/KV 头/头维/上下文 |
| S30 | openbmb/MiniCPM5-15B-A2.5B 模型卡 | https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B | 官方 | 15B/2.5B、28 层、160 专家、top-16、524K、DSpark、iPhone 速度、llama.cpp b12847 |
| S31 | openbmb/MiniCPM5-15B-A2.5B config.json | https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B/raw/main/config.json | 官方 | 架构参数 |
| S32 | openbmb/MiniCPM5-15B-A2.5B-GGUF | https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-GGUF | 数据 | BF16/Q4_K_M/Q8_0 文件大小 |
| S33 | openbmb/MiniCPM5-15B-A2.5B-DSpark | https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B-DSpark | 官方 | DSpark draft 存在/用法 |
| S34 | google/gemma-4-E2B-it-qat-q4_0-gguf 模型卡 | https://huggingface.co/google/gemma-4-E2B-it-qat-q4_0-gguf | 官方 | Gemma 4 家族、QAT 四种检查点、assistant 精度约束、架构/上下文 |
| S35 | Gemma 4 Technical Report（arXiv:2607.02770） | https://arxiv.org/abs/2607.02770 | 论文 | 模型技术报告（模型卡引用） |
| S36 | Qwen3.5 官方仓库（示例/README） | https://huggingface.co/Qwen/Qwen3.5-4B | 官方 | 模型卡/部署命令（各尺寸） |

## 2. 官方文档与工具链

| ID | 来源 | URL | 类型 | 用途 |
|---|---|---|---|---|
| S37 | llama.cpp quantize README | https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md | 官方 | 量化类型表、选项、mmproj 建议、TQ1_0/PTQ1_0、示例 |
| S38 | llama.cpp imatrix README | https://github.com/ggml-org/llama.cpp/blob/master/tools/imatrix/README.md | 官方 | imatrix 参数、`--dkl-probe`、output/embedding 建议、统计 |
| S39 | llama.cpp server README | https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md | 官方 | KV 类型、MoE 卸载、`--fit`、`--spec-type`、sidecars、prompt cache |
| S40 | llama.cpp perplexity README | https://github.com/ggml-org/llama.cpp/blob/master/tools/perplexity/README.md | 官方 | PPL/KLD 定义、Llama-3.1-8B 表、注意 |
| S41 | llama.cpp gguf-split README | https://github.com/ggml-org/llama.cpp/blob/master/tools/gguf-split/README.md | 官方 | 分片/合并参数 |
| S42 | llama.cpp ggml-cpu CMakeLists | https://github.com/ggml-org/llama.cpp/blob/master/ggml/src/ggml-cpu/CMakeLists.txt | 官方 | AVX/AVX512/AMX、ARM NEON/SVE/SME、KleidiAI v1.32.0、repack |
| S43 | llama.cpp 仓库 | https://github.com/ggml-org/llama.cpp | 官方 | 构建/版本/工具总览 |
| S44 | Unsloth：Qwen3.5 文档 | https://unsloth.ai/docs/models/qwen3.5 | 官方/第三方 | 内存表、GGUF 大小表、`--reasoning off`、KV bf16 提示、Ollama mmproj 警告、KLD 基准说明 |
| S45 | Unsloth：Qwen3.5 GGUF benchmarks | https://unsloth.ai/docs/models/qwen3.5/gguf-benchmarks.md | 官方/第三方 | 99.9% KLD、MXFP4 退役说明、第三方 750-prompt 评测 |
| S46 | vLLM Quantization 总览 | https://docs.vllm.ai/en/latest/features/quantization/ | 官方 | 支持格式、硬件矩阵、回退警告、Strict 模式 |
| S47 | vLLM Quantized KV Cache | https://docs.vllm.ai/en/latest/features/quantization/quantized_kvcache.html | 官方 | FP8/NVFP4 KV、校准、skip layers、FA3 语义 |
| S48 | vLLM Speculative Decoding | https://docs.vllm.ai/en/latest/features/speculative_decoding/ | 官方 | 方法选择表、DSpine/DFlash/DSpark、无损性、参数 |
| S49 | vLLM llm-compressor INT4 W4A16 | https://docs.vllm.ai/en/latest/features/quantization/llm_compressor/int4.html | 官方 | W4A16 示例、校准建议、BOS 注意 |
| S50 | vLLM llm-compressor FP8 W8A8 | https://docs.vllm.ai/en/latest/features/quantization/llm_compressor/fp8.html | 官方 | FP8_DYNAMIC、硬件、在线 FP8 |
| S51 | vLLM BitsAndBytes | https://docs.vllm.ai/en/latest/features/quantization/bnb.html | 官方 | bnb 插件/加载方式 |
| S52 | llm-compressor 仓库 | https://github.com/vllm-project/llm-compressor | 官方 | 工具定位/示例目录 |
| S53 | GPTQModel 仓库 | https://github.com/ModelCloud/GPTQModel | 官方 | 支持格式、版本/特性、FFN/量化方法列表 |
| S54 | GPTQModel 量化指南 | https://github.com/ModelCloud/GPTQModel/blob/main/docs/quantization-guide.md | 官方 | API、desc_act/attention sink 坑、校准、FP8 load-only |
| S55 | GPTQModel CLI 文档 | https://github.com/ModelCloud/GPTQModel/blob/main/docs/cli.md | 官方 | `gptqmodel doctor`、检查点检查 |
| S56 | AutoAWQ 仓库 | https://github.com/casper-hansen/AutoAWQ | 官方 | 弃用说明、W4A16 GEMV/GEMM、高 batch 无加速 |
| S57 | AutoRound 仓库 | https://github.com/intel/auto-round | 官方 | 0.17.0、SignRound V1/V2、QAD、校准 mix、GGUF、MXFP4/NVFP4、7B 成本 |
| S58 | Optimum Intel / OpenVINO 导出文档 | https://huggingface.co/docs/optimum-intel/en/openvino/export | 官方 | `--weight-format`/`--quant-mode`/ratio/AWQ/GPTQ/sensitivity |
| S59 | NVIDIA Model Optimizer 仓库 | https://github.com/NVIDIA/Model-Optimizer | 官方 | 更名、QAD/剪枝/投机/NVFP4、2026 公告 |
| S60 | NVIDIA Model Optimizer 量化指南 | https://nvidia.github.io/Model-Optimizer/guides/1_quantization.html | 官方 | 模拟量化/导出、支持工具 |
| S61 | MLC LLM Configure Quantization | https://llm.mlc.ai/docs/compilation/configure_quantization.html | 官方 | q4f16_1/FP8、校准流程 |
| S62 | RKLLM 仓库 | https://github.com/airockchip/rknn-llm | 官方 | v2.0.0 changelog（W4A8/W4A16/混合精度/上下文）、支持模型、演示命令 |
| S63 | Radxa RKLLM 使用文档 | https://docs.radxa.com/rock5/rock5b/app-development/ai/rkllm-usage | 官方/第三方 | 转换流程、max_context、性能表、板端命令 |
| S64 | RKNN-Toolkit2 仓库 | https://github.com/airockchip/rknn-toolkit2 | 官方 | 量化/混合量化示例（具体类型以版本为准） |
| S65 | Arm：Trace KleidiAI and SME2 acceleration in llama.cpp | https://learn.arm.com/learning-paths/mobile-graphics-and-gaming/performance_llama_cpp_sme2/kleidiai_integration | 官方 | KleidiAI 在 llama.cpp 的路径、数据类型、SME2→I8MM→DotProd |
| S66 | KleidiBench findings（第三方） | https://yannan000.github.io/kleidibench/docs/FINDINGS.html | 实测 | Q8_0/Q4_0/Q4_K_M 对比、repack 2× 内存、线程扩展、质量 |
| S67 | HQQ 官方博客 | https://dropbox.github.io/hqq_blog/ | 官方 | 无校准/抗离群/HQQ+ |
| S68 | HQQ 仓库 | https://github.com/dropbox/hqq | 官方 | 实现/格式 |
| S69 | Qwen3.5-4B-GGUF 文件 API（示例） | https://huggingface.co/api/models/unsloth/Qwen3.5-4B-GGUF/tree/main | 数据 | 精确字节数/文件列表 |
| S70 | Qwen3.5-0.8B-GGUF 文件 API（示例） | https://huggingface.co/api/models/unsloth/Qwen3.5-0.8B-GGUF/tree/main | 数据 | 精确字节数/文件列表 |

## 3. 论文（arXiv/会议）

| ID | 论文 | URL | 用途/关键结论 |
|---|---|---|---|
| P1 | GPTQ | https://arxiv.org/abs/2210.17323 | 175B/4 GPU 小时、3–4 bit、3.25×/4.5× 加速 |
| P2 | AWQ | https://arxiv.org/abs/2306.00978 | 激活感知保护显著权重、4× 体积/3–4× 加速、TinyChat |
| P3 | SmoothQuant | https://arxiv.org/abs/2211.10438 | W8A8、1.56× 加速/2× 内存、530B 单节点 |
| P4 | LLM.int8 | https://arxiv.org/abs/2208.07339 | 离群特征混合精度、INT8 推理 |
| P5 | QLoRA | https://arxiv.org/abs/2305.14314 | NF4、double quant、paged optimizers、65B/48GB |
| P6 | LLM-QAT | https://arxiv.org/abs/2305.17888 | data-free QAT、权/激活/KV 4-bit、LLaMA 7/13/30B |
| P7 | FP8 Formats for Deep Learning | https://arxiv.org/abs/2209.05433 | E4M3/E5M2 定义与训练有效性 |
| P8 | KIVI | https://arxiv.org/abs/2402.02750 | K per-channel、V per-token；2-bit KV；2.6× 内存/4× batch |
| P9 | SparseGPT | https://arxiv.org/abs/2301.00774 | 50% 稀疏 one-shot、无重训、2:4 |
| P10 | Wanda | https://arxiv.org/abs/2306.11695 | 权重×激活范数、无重训、50% 稀疏 |
| P11 | LLM-Pruner | https://arxiv.org/abs/2305.11627 | 结构化剪枝、梯度、LoRA 3h/50K |
| P12 | SliceGPT | https://arxiv.org/abs/2401.15024 | 删行/列、25% 参数、99%/99%/90%、64%/66% 计算 |
| P13 | ShortGPT | https://arxiv.org/abs/2403.03853 | Block Influence、层删除、与量化正交 |
| P14 | Minitron（Compact Language Models via Pruning and KD） | https://arxiv.org/abs/2407.14679 | <3% 数据、40× token、MMLU +16%、1.8× 家族算力节省 |
| P15 | Sheared LLaMA | https://arxiv.org/abs/2310.06694 | 7B→1.3B/2.7B、3% 从零算力 |
| P16 | REAP | https://arxiv.org/abs/2510.13999 | MoE 专家剪枝、50% 近无损（代码生成）、优于合并 |
| P17 | EAGLE | https://arxiv.org/abs/2401.15077 | 特征级 draft、Llama2-70B 2.7–3.5×、吞吐 2× |
| P18 | EAGLE-3 | https://arxiv.org/abs/2503.01840 | 训练时测试、多层特征融合、最高 6.5×、1.4× over EAGLE-2 |
| P19 | Medusa | https://arxiv.org/abs/2401.10774 | 多解码头、树注意力、2.2×/2.3–3.6× |
| P20 | DSpark | https://arxiv.org/abs/2607.05147 | 半自回归+置信度调度、60–85% per-user vs MTP-1、DeepSeek-V4 |
| P21 | DFlash | https://arxiv.org/abs/2602.06036 | block diffusion draft、>6× 无损、比 EAGLE-3 最高 2.5×、ICML 2026 |
| P22 | LayerSkip | https://arxiv.org/abs/2404.16710 | 层 dropout/早退/自投机、2.16×/1.82×/2.0× |
| P23 | PagedAttention/vLLM | https://arxiv.org/abs/2309.06180 | 分页 KV、2–4× 吞吐、近零浪费 |
| P24 | FlashAttention | https://arxiv.org/abs/2205.14135 | IO-aware 分块、精确注意力、训练加速 |
| P25 | GQA | https://arxiv.org/abs/2305.13245 | GQA、5% 预训练算力 uptrain、质量近 MHA/速度近 MQA |
| P26 | MQA | https://arxiv.org/abs/1911.02150 | 单 KV 头、速度/质量权衡 |
| P27 | DeepSeek-V2 / MLA | https://arxiv.org/abs/2405.04434 | MLA、KV −93.3%、吞吐 5.76×、236B/21B |
| P28 | SignRound（AutoRound） | https://arxiv.org/abs/2309.05516 | 签名梯度下降优化舍入 |
| P29 | SignRoundV2 | https://arxiv.org/abs/2512.04746 | 极低比特 PTQ 改进（AutoRound V2） |
| P30 | NVIDIA NVFP4 博客 | https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/ | 厂商博客；NVFP4 结构、4.5 bits/value、相对 FP8 ≤1%（DeepSeek-R1-0528） |
| P31 | HQQ 论文/博客 | https://dropbox.github.io/hqq_blog/ | 官方博客；半二次量化、无校准 |
| P32 | Gemma 4 Technical Report | https://arxiv.org/abs/2607.02770 | 论文；Gemma 4 家族/QAT 背景 |

> 说明：部分论文的 arXiv ID 经 Semantic Scholar/arXiv 页面核对（如 SparseGPT 为 2301.00774，而非 2301.07041；HQQ 以官方博客/仓库为准，不强行引用错误 ID）。正文中的论文数字均为摘要/论文口径，未逐篇复现。

## 4. 第三方背景/工程资料（不作为唯一依据）

| ID | 来源 | URL | 用途 |
|---|---|---|---|
| B1 | DeepSeek DSpark 独立指南（非官方） | https://deepseek.ai/blog/inside-deepseek-dspark-lossless-inference | 仅背景；正文未将其作为官方数据，DSpark 数据取自 arXiv 2607.05147 |
| B2 | DeepSeek DSpark SGLang 博客 | https://lmsys.org/blog/2026-07-06-dspark-sglang | 了解 SGLang 集成（未逐字引用） |
| B3 | RedHatAI DeepSeek-V4-Flash DFlash speculator | https://huggingface.co/RedHatAI/DeepSeek-V4-Flash-speculator.dflash | 了解 DFlash 5 层滑动窗口 draft（未作为核心数字） |
| B4 | DeepSpec 仓库 | https://github.com/deepseek-ai/DeepSpec | DSpark/投机解码训练代码背景 |
| B5 | 2026-12 arXiv DSpark/DFlash 搜索摘要 | （搜索结果） | 用于发现论文；结论仍以 arXiv 摘要为准 |
| B6 | RKNN-Toolkit2 量化类型第三方整理（2026-10） | https://blog.armsom.org/zh/articles/093-rockchip-rknn-toolkit2-api | 辅助核对 quantized_dtype；正文已标注“以官方文档为准” |
| B7 | Qwen3.5-35B Unsloth 内存/GGUF 表 | https://unsloth.ai/docs/models/qwen3.5 | 内存建议；文件大小以 HF API 为准 |
| B8 | Fluffy/KleidiBench 等第三方 | https://yannan000.github.io/kleidibench/docs/FINDINGS.html | 实测对照（非官方） |

## 5. 关键文件大小与参数计数（HF API，2026-12-29）

> 说明：HF API 返回字节数；下表换算为 GiB（÷2³⁰）。网页十进制 GB 会大约 7.4%。`total` 为 `safetensors.total`（含视觉/MTP 等）。

### 5.1 参数计数

| 模型 | HF `safetensors.total` | 备注 |
|---|---:|---|
| Qwen3.5-0.8B | 873,438,784 | 文本 BF16 文件约 0.759B 参数 + 视觉/MTP |
| Qwen3.5-2B | 2,274,069,824 | 文本 BF16 约 1.89B |
| Qwen3.5-4B | 4,659,865,088 | 文本 BF16 约 4.21B |
| Qwen3.5-9B | 9,653,104,368 | 文本 BF16 约 8.95B（untied lm_head） |
| Qwen3.5-27B | 27,781,427,952 | 文本约 26.9B（估算） |
| Qwen3.5-35B-A3B | 35,951,822,704 | 路由专家约 32.2B（估算） |
| Qwen3.6-27B | 27,781,427,952 | 同架构 |
| Qwen3.8-27B | 27,781,427,952 | 同架构 |
| MiniCPM5-15B-A2.5B | 15,002,556,640 | 激活官方 2.5B |
| R1-Distill-Qwen-1.5B | 1,777,088,000 | — |
| R1-Distill-Qwen-7B | 7,615,616,512 | — |
| R1-Distill-Llama-8B | 8,030,261,248 | — |
| R1-Distill-Qwen-14B | 14,770,033,664 | — |

### 5.2 GGUF 文件大小（GiB）

| 模型 | BF16/F16 | Q4_K_M | Q3_K_M | Q8_0 | Q2（注） | mmproj F16 |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3.5-0.8B | 1.413 | 0.496 | 0.438 | 0.756 | 0.389（UD-Q2_K_XL） | 0.191 |
| Qwen3.5-2B | 3.52 | 1.19 | 1.03 | 1.87 | 0.90（UD-Q2_K_XL） | 0.62 |
| Qwen3.5-4B | 7.846 | 2.553 | 2.136 | 4.175 | 1.808（UD-Q2_K_XL） | 0.626 |
| Qwen3.5-9B | 16.69 | 5.29 | 4.35 | 8.87 | 3.84（UD-Q2_K_XL） | 0.86 |
| Qwen3.5-27B | ≈50.1（估） | 15.59 | 12.58 | 26.63 | 10.44（UD-Q2_K_XL） | 0.86 |
| Qwen3.5-35B-A3B | ≈64.5（估） | 20.50 | 15.23 | 34.37 | 11.32（UD-Q2_K_XL） | 0.84 |
| Qwen3.6-27B | ≈50.1（估） | 15.66 | 12.65 | 26.63 | 11.04（UD-Q2_K_XL） | 0.86 |
| Qwen3.8-27B | ≈50.1（估） | 15.43（UD-Q4_K_M） | 12.24（UD-Q3_K_XL） | 27.05 | 9.27（UD-Q2_K_XL） | 0.86 |
| MiniCPM5-15B-A2.5B | 27.97 | 8.49 | — | 14.87 | — | — |
| R1-Distill-Qwen-1.5B | 3.32 | 1.04 | 0.86 | 1.76 | 0.70（Q2_K） | — |
| R1-Distill-Qwen-7B | 14.19 | 4.36 | 3.55 | 7.54 | 2.81（Q2_K） | — |
| R1-Distill-Llama-8B | 14.97 | 4.58 | 3.74 | 7.95 | 2.96（Q2_K） | — |
| R1-Distill-Qwen-14B | 27.52 | 8.37 | 6.84 | 14.62 | 5.37（Q2_K） | — |

> Qwen3.5-0.8B/4B 的原始字节数示例：0.8B Q4_K_M 532,517,120 B；4B Q4_K_M 2,740,937,888 B；4B BF16 8,424,393,632 B；4B mmproj F16 672,423,616 B。其余原始字节数见 HF API 文件树。

### 5.3 官方量化 checkpoint 总大小

| Checkpoint | 总大小（GB，十进制） | 换算 GiB | 说明 |
|---|---:|---:|---|
| Qwen3.5-27B-GPTQ-Int4 | 28.16 | 26.23 | 仅 MLP 量化；排除 attention/embedding/shared/mtp/visual |
| Qwen3.5-35B-A3B-GPTQ-Int4 | 22.74 | 21.18 | 仅路由专家量化；同上排除 |
| Qwen3.5-27B-FP8 | 28.75 | 26.78 | FP8 权重/激活（含视觉/MTP） |
| Qwen3.5-35B-A3B-FP8 | 34.89 | 32.49 | 同上 |

## 6. 版本与日期记录

- llama.cpp 文档：`master` 分支于 2026-12-29 读取；quantize README 含 TQ1_0/PTQ1_0、`--target-scoring measured`；server README 含 `--spec-type`（draft-dspark/dflash/dflash2/eagle3/mtp/lilicorr、ngram-*）、`--n-cpu-moe`、`--moe-cache-mib`。
- vLLM 文档：latest/stable 于 2026-12-29 读取；Quantized KV Cache 页脚 2026-12-28；Speculative Decoding 页脚 2026-12-12；Quantization 总览含 W8A8→W8A16 回退说明。
- GPTQModel：main 分支；8.0.0 未发布；文档含 `desc_act` attention-sink 警告（issue #4742/#4393/#6498）。
- AutoRound：0.17.0；2026-11 校准 mix、2026-12 QAD 更新。
- AutoAWQ：README 明确已弃用（最后测试 Torch 2.6.0/Transformers 4.51.3）。
- Unsloth Qwen3.5 文档：2026-03-17 更新（Unsloth Desktop）、2026-03-05 更新（GGUF 重传、MXFP4 退役）。
- RKLLM：v2.0.0 changelog（W4A8/W4A16、移除上下文限制等）。
- Gemma 4 QAT 模型卡：2026-05/06 发布（HF createdAt 见元数据快照）。

## 7. 未作为唯一依据/待核实来源

- 仅用于发现线索的搜索摘要（DSpark/DFlash、Qwen3.5 GGUF、RKNN 量化等）；关键数字已回到 arXiv/官方仓库/模型卡核对。
- `deepseek.ai` 独立指南（非 DeepSeek 官方）：只用于背景，不作为 DSpark 数字来源。
- RKNN quantized_dtype 列表：第三方 2026-10 整理；正文已标注“以官方文档为准”，未在本存档中冒充官方原文。
- DFlash2/DSpine 的架构细节：分别来自 llama.cpp/vLLM 文档与模型变体命名，未找到/未读完对应论文；正文标为“待核实”。
- Qwen3.8-27B UD-Q2_K_XL 9.27 GiB 的配方差异：未核实原因；正文已提示不要跨代比较 Q2 质量。

---

*本存档与 `03-量化压缩与加速.md`、`facts-compression.md` 配套使用。*
