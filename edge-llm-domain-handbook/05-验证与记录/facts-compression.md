# facts-compression.md — “模型压缩、量化与推理加速”事实核验与计算记录

> 专题：03-量化压缩与加速
> 核验日期：**2026-12-29**
> 配套：`01-调研资料/03-量化压缩与加速.md`、`06-来源存档/sources-compression.md`
> 方法：官方模型卡/配置/仓库 + HF API 读取 + arXiv/会议论文 + 官方文档；第三方实测单独标注；公式估算给出假设。来源编号见 `sources-compression.md`（S/P 编号）。

## 0. 单位与口径

- 模型体积：**GiB（2³⁰ 字节）**；HF API 返回字节数，本文用 `字节数 ÷ 1,073,741,824` 换算。
- 网页十进制 GB：`1 GiB = 1.073741824 GB`；同一文件十进制数值会比 GiB 大约 7.4%。
- KV cache：KiB/MiB/GiB（binary）；吞吐 token/s；参数 B=10⁹。
- “文本参数量”指从文本 BF16 GGUF 文件推算的 LLM 部分参数量（文件字节 ÷ 2），不含独立 mmproj；若文件含 MTP，则含少量 MTP 参数。
- “有效 bpw” = 文件字节 × 8 ÷ 文本参数量；用于端侧预算，不等同于权重平均位宽。
- 所有“估算”在正文和本文件都标注了公式/假设；未实测。

---

## 1. 高置信度事实（官方/论文直接支持）

| ID | 事实 | 来源 | 类型 | 状态/备注 |
|---|---|---|---|---|
| F01 | Qwen3.5-0.8B：24 层，其中 6 层 full_attention、18 层 linear_attention；hidden 1024；8 Q 头/2 KV 头/头维 256；vocab 248320；tied；context 262144；MTP 1 层 | S1/S2 | 官方 | 已核实 |
| F02 | Qwen3.5-2B：24 层（6 full/18 linear）；hidden 2048；8 Q/2 KV/256；intermediate 6144；tied | S3 | 官方 | 已核实 |
| F03 | Qwen3.5-4B：32 层（8 full/24 linear）；hidden 2560；16 Q/4 KV/256；intermediate 9216；tied | S4 | 官方 | 已核实 |
| F04 | Qwen3.5-9B：32 层（8 full/24 linear）；hidden 4096；16 Q/4 KV/256；intermediate 12288；untied | S5 | 官方 | 已核实 |
| F05 | Qwen3.5-27B：64 层（16 full/48 linear）；hidden 5120；24 Q/4 KV/256；intermediate 17408；untied | S6 | 官方 | 已核实 |
| F06 | Qwen3.5-35B-A3B：40 层（10 full/30 linear）；hidden 2048；16 Q/2 KV/256；256 路由专家、top-8、shared expert intermediate 512；untied | S7 | 官方 | 已核实 |
| F07 | Qwen3.6-27B / Qwen3.8-27B 的 config 与 Qwen3.5-27B 同架构（64 层/16 full/4 KV/256 等） | S8/S9 | 官方 | 已核实（配置字段一致） |
| F08 | Qwen3.5-35B-A3B 的 `moe_intermediate_size=512`、`num_experts=256`、`num_experts_per_tok=8`、`shared_expert_intermediate_size=512` | S7 | 官方 | 已核实 |
| F09 | MiniCPM5-15B-A2.5B：15B total/2.5B active；28 层；hidden 2048；32 Q/2 KV/head_dim 128；vocab 130560；160 路由专家 top-16 + 1 shared；context 524288；无线性注意力 | S30/S31 | 官方 | 已核实 |
| F10 | Gemma 4 QAT 提供四类检查点：unquantized QAT(Q4_0)、GGUF(Q4_0)、mobile wNa8o8（E2B/E4B）、compressed-tensors w4a16（vLLM）；assistant 必须同精度 QAT | S34 | 官方 | 已核实 |
| F11 | Gemma 4 E2B：2.3B effective（5.1B with embeddings）；35 层；sliding window 512；context 128K；vision encoder ~150M；audio ~300M | S34 | 官方 | 已核实 |
| F12 | Gemma 4 26B-A4B：25.2B total/3.8B active；30 层；sliding window 1024；8 active/128 total + 1 shared；context 256K | S34 | 官方 | 已核实 |
| F13 | Gemma 4 家族：E2B/E4B/12B/26B-A4B/31B；E2B/E4B/12B 支持音频；12B 为 encoder-free unified；14B 不适用 | S34 | 官方 | 已核实 |
| F14 | Qwen3.5 系列 context 262144；201 语言；vLLM/SGLang/KTransformers 支持；MTP 可用于投机解码；vLLM 示例 `qwen3_next_mtp` | S1/S16 | 官方 | 已核实 |
| F15 | Qwen3.5-27B-GPTQ-Int4 的 `quantization_config`：bits=4/group_size=128/sym=true/true_sequential=true/quant_method=gptq；dynamic 排除 lm_head、embed_tokens、attn.*、shared_expert.*、mtp.*、visual.* | S10 | 官方 | 已核实 |
| F16 | Qwen3.5-35B-A3B-GPTQ-Int4 的 `quantization_config` 同样排除上述项（只量化路由专家） | S11 | 官方 | 已核实 |
| F17 | Qwen3.5-27B-GPTQ-Int4 总文件 28.16 GB（26.23 GiB）；FP8 28.75 GB（26.78 GiB）；35B-A3B GPTQ 22.74 GB（21.18 GiB）；FP8 34.89 GB（32.49 GiB） | S12–S15 | 官方 API | 已核实（所有 .safetensors 之和） |
| F18 | Qwen3.5-0.8B/2B/4B/9B 的 BF16 文本 GGUF 分别 1.517/3.78/8.424/17.92 GB（十进制）；对应文本参数约 0.758/1.89/4.21/8.96B | S17–S20/S69/S70 | API/换算 | 已核实（字节 ÷2） |
| F19 | Qwen3.5-4B Q4_K_M 文件 2,740,937,888 B（2.553 GiB）；Q3_K_M 2,293,388,448 B（2.136 GiB）；Q8_0 4,482,403,488 B（4.175 GiB）；UD-Q2_K_XL 1,940,825,248 B（1.808 GiB） | S19 | API | 已核实 |
| F20 | Qwen3.5-0.8B Q4_K_M 532,517,120 B（0.496 GiB）；Q3_K_M 470,167,808（0.438）；Q8_0 811,843,840（0.756）；UD-Q2_K_XL 417,718,528（0.389） | S17 | API | 已核实 |
| F21 | Qwen3.5-35B-A3B Q4_K_M 20.50 GiB；Q3_K_M 15.23；Q8_0 34.37；UD-Q2_K_XL 11.32；MXFP4_MOE 20.11 GiB | S22 | API | 已核实 |
| F22 | MiniCPM5-15B-A2.5B BF16 27.97 GiB、Q4_K_M 8.49 GiB、Q8_0 14.87 GiB | S32 | API | 已核实 |
| F23 | R1-Distill-Qwen-1.5B/7B/Llama-8B/14B 的 HF 总参数分别为 1,777,088,000 / 7,615,616,512 / 8,030,261,248 / 14,770,033,664 | HF API | API | 已核实 |
| F24 | R1-Distill 四个 config：1.5B 28 层/2 KV/128；7B 28 层/4 KV/128；Llama-8B 32 层/8 KV/128；14B 48 层/8 KV/128；`max_position_embeddings=131072` | S29 | 官方 | 已核实；实际可用长度另见 §4 |
| F25 | llama.cpp quantize README：Q4_K_M 在 Llama-3.1-8B 上 4.8944 bpw、4.58 GiB；Q8_0 8.5008 bpw、7.95 GiB；Q2_K 3.1593 bpw、2.95 GiB | S37 | 官方 | 已核实 |
| F26 | llama.cpp 新增 TQ1_0（1.6875 bpw）/PTQ1_0（1.75 bpw，组 128）；PTQ1_0 需 `--pure`、行宽 128 的倍数，否则回退 Q4_0/F16 | S37 | 官方 | 已核实 |
| F27 | llama-imatrix：`--process-output` 默认 false；README 明确 output.weight/tied token_embd 通常不建议用 imatrix；`--dkl-probe` 测量“只量化一个张量”的平均 ΔKL | S38 | 官方 | 已核实 |
| F28 | llama.cpp PPL 表（Llama-3.1-8B/Wikitext-2）：Q4_K_M 加 imatrix PPL 6.383/KLD 0.028152；无 imatrix 6.407/0.031273；Q3_K_M 6.734/0.084358；Q2_K 8.648/0.332223；F16 6.233/0.000551 | S40 | 官方 | 已核实；条件为表中 revision/RTX 4090 |
| F29 | llama.cpp server README：KV 类型 f32/f16/bf16/f8_e4m3/q8_0/q4_0/q4_1/iq4_nl/q5_0/q5_1；`--n-cpu-moe`/`--cpu-moe`/`--moe-cache-mib`；`--spec-type` 含 draft-eagle3/draft-mtp/draft-dflash/draft-dspark/draft-dflash2/ngram-* | S39 | 官方 | 已核实（2026-12 master） |
| F30 | vLLM 16-bit hardware matrix：AWQ 不支持 Volta/AMD/ARM；GPTQ 支持 Volta+、AMD 不支持；W8A8 支持 Turing+ NVIDIA 与 x86/ARM CPU；W4A8 仅 ARM CPU；FP8 支持 Ada+/Hopper/Blackwell 与 AMD | S46 | 官方 | 已核实（2026-12 版） |
| F31 | vLLM 会在 kernel 不支持请求的激活量化时回退 W8A8→W8A16、W4A4→W4A16；`VLLM_STRICT_QUANT_SCHEME=1` 禁止回退 | S46 | 官方 | 已核实 |
| F32 | vLLM FP8_DYNAMIC：权重静态 per-channel、激活动态 per-token、无需校准；FP8 需 CC≥8.9，Turing/Ampere 以 W8A16 运行 | S50 | 官方 | 已核实 |
| F33 | vLLM KV：`--kv-cache-dtype` 支持 auto/fp8/fp8_e4m3/fp8_e5m2/nvfp4（dense MLA）/nvfp4_swa_fp8 等；可用 `--kv-cache-dtype-skip-layers sliding_window` 跳过 sliding-window 层 | S47 | 官方 | 已核实 |
| F34 | vLLM 投机解码：支持 EAGLE、MTP、draft_model、n-gram、suffix、DFlash、DSpark、DSpine（走 DFlash path）、DFly、LiLiCorr 等；FLy 为 lossy；标准拒绝采样理论无损（浮点/批差异除外） | S48 | 官方 | 已核实 |
| F35 | AutoAWQ 已正式弃用；最后测试 Torch 2.6.0/Transformers 4.51.3；vLLM 通过 llm-compressor 接管 AWQ | S56 | 官方 | 已核实 |
| F36 | GPTQModel 文档：`desc_act=True` 会关闭 group-aware 排序，可能放大 attention sink 伤害；Llama-3.1-8B 曾出现极差 PPL（issue #4742）；可用 sink 排除/row cap 缓解；Llama-3.2-1B 默认 QQQ 从 PPL 135 降到 10.9 | S54 | 官方 | 已核实（仓库文档） |
| F37 | AutoRound 0.17.0：推荐 W4A16；支持 W2A16/W3A16/W8A16/MXFP4/NVFP4/FP8/GGUF；2026-11 ≥4-bit 默认校准 75% UltraChat+25% OpenCode；QAD W2A16 MATH-500 25.00→52.13（Pile-10k），code/math 校准 86.10/75.31 | S57 | 官方 | 已核实（作者实验，条件见仓库） |
| F38 | RKLLM v2.0.0：RK3588 新增 W4A8/W4A16、W8A8 精度改进、混合精度、移除转换期上下文限制、导出不含 lm_head、线性注意力 prefix reuse；v1.x 模型与 v2.0.0 Runtime 不兼容 | S62 | 官方 | 已核实 |
| F39 | RKLLM 性能（Radxa）：Qwen2.5-1.5B 15.44 t/s、TinyLlama-1.1B 15.03、Qwen-1.8B 14.18、Phi-3 3.8B 6.46、ChatGLM3-6B 3.67（RK3588，W8A8） | S63 | 实测（第三方文档） | 已核实来源；未复测 |
| F40 | KleidiBench：Qwen2.5-3B/Arm Neoverse N2 4 vCPU：Q8_0 prefill 62.2→107.7（1.73×，KleidiAI），Q4_0 70.2→70.9（1.01×）；Q4_0 naive 27.9 prefill/14.0 decode，default repack 70.3/19.6；repack 峰值 RSS 约 2×（Gemma 4 12B 6.7→12.7 GB） | S66 | 实测（第三方） | 已核实来源；未复测 |
| F41 | GPTQ 论文：175B 约 4 GPU 小时；3/4-bit 几乎无损；2-bit/三元可行但下降；A100 3.25×、A6000 4.5× | P1 | 论文 | 已核实摘要 |
| F42 | AWQ 论文：4× 体积、3–4× 加速（桌面→IoT）；TinyChat | P2 | 论文 | 已核实摘要 |
| F43 | SmoothQuant：W8A8、最高 1.56× 加速、2× 内存、530B 单节点 | P3 | 论文 | 已核实摘要 |
| F44 | QLoRA：65B 单 48GB GPU；NF4/double quant/paged optimizers；4-bit 底座+LoRA | P5 | 论文 | 已核实摘要 |
| F45 | LLM-QAT：data-free 蒸馏；权重/激活/KV 到 4-bit；LLaMA 7/13/30B；低比特明显优于训练-free | P6 | 论文 | 已核实摘要 |
| F46 | KIVI：K 按通道、V 按 token；2-bit KV；峰值内存（含权重）2.6× 降低；batch 4×；吞吐 2.35–3.47× | P8 | 论文 | 已核实摘要 |
| F47 | SliceGPT：25% 参数删除；LLAMA2-70B/OPT-66B/Phi-2 保持 99%/99%/90% 零样本；计算降至 64%/66%（24GB/40GB） | P12 | 论文 | 已核实摘要 |
| F48 | Minitron：<3% 原始训练数据；每模型最多 40× 更少 token；全家族 1.8× 算力节省；MMLU 比从零训练最高 +16% | P14 | 论文 | 已核实摘要 |
| F49 | REAP：moE 专家剪枝 saliency=router gate×activation norm；20B–1T；50% 专家压缩在代码生成近无损（Qwen3-Coder-480B/Kimi-K2）；生成任务剪枝优于合并 | P16 | 论文 | 已核实摘要；具体模型/数据见论文 |
| F50 | EAGLE：Llama2-70B 2.7–3.5×、吞吐 2×；EAGLE-3：最高 6.5×、比 EAGLE-2 约 1.4×、SGLang batch64 吞吐 1.38×；Medusa-1 >2.2×、Medusa-2 2.3–3.6× | P17–P19 | 论文 | 已核实摘要 |
| F51 | DSpark：半自回归+置信度调度；相对 MTP-1 单用户 +60–85%（匹配吞吐）；DeepSeek-V4 生产流量；arXiv 2607.05147 | P20 | 论文 | 已核实摘要；厂商/论文条件 |
| F52 | DFlash：block diffusion draft；>6× 无损；比 EAGLE-3 最高 2.5×；ICML 2026 | P21 | 论文 | 已核实摘要 |
| F53 | LayerSkip：训练时层 dropout+共享 exit loss；CNN/DM 2.16×、代码 1.82×、TOPv2 2.0× | P22 | 论文 | 已核实摘要 |
| F54 | PagedAttention：KV 分页/共享；相对 FasterTransformer/Orca 同延迟吞吐 2–4×；近零 KV 浪费 | P23 | 论文 | 已核实摘要 |
| F55 | FlashAttention：IO-aware 分块、精确注意力；BERT-large 15%、GPT-2 3×、LRA 2.4× | P24 | 论文 | 已核实摘要 |
| F56 | GQA：可从 MHA 用约 5% 预训练算力 uptrain；质量近 MHA、速度近 MQA | P25 | 论文 | 已核实摘要 |
| F57 | DeepSeek-V2 MLA：236B 总/21B 激活；KV cache −93.3%；最大生成吞吐 5.76×；128K 上下文 | P27 | 论文 | 已核实摘要 |
| F58 | NVFP4：E2M1 + 每 16 值 FP8 E4M3 scale + 每张量 FP32；约 4.5 bits/value；比 FP16 小约 3.5×、比 FP8 小约 1.8×；DeepSeek-R1-0528 相对 FP8 ≤1% | P30 | 厂商博客 | 已核实（厂商自报） |
| F59 | SparseGPT：至少 50% 稀疏 one-shot、无重训；2:4 半结构化 | P9 | 论文 | 已核实摘要 |
| F60 | Wanda：权重幅度×输入激活范数；无需重训；50% 稀疏；LLaMA/LLaMA-2 | P10 | 论文 | 已核实摘要 |
| F61 | LLM-Pruner：结构化剪枝、梯度；LoRA 约 3 小时/50K 数据恢复；LLaMA/Vicuna/ChatGLM | P11 | 论文 | 已核实摘要 |
| F62 | ShortGPT：Block Influence 度量；层删除；与量化正交 | P13 | 论文 | 已核实摘要 |
| F63 | Sheared LLaMA：7B→1.3B/2.7B；约 3% 从零训练算力；继续预训练 | P15 | 论文 | 已核实摘要 |
| F64 | MiniCPM5 iPhone 18 Pro Max：无内存约束 52 t/s；约 3GB 内存/LES 1.0 30 t/s；专家预取准确率 +11% | S30 | 厂商/官方 | 已核实（自报） |
| F65 | Unsloth：Qwen3.5-397B-A17B UD-Q4_K_XL 在单 24GB GPU+256GB RAM 上 MoE offload 25+ t/s | S44 | 厂商/官方 | 已核实（自报） |
| F66 | 许可证：Qwen3.5/3.6/3.8、Gemma 4、MiniCPM5 为 Apache-2.0；DeepSeek-R1-Distill 为 MIT | HF API/S34 | 官方 | 已核实 |

---

## 2. 公式估算与推导（需复测）

### C1 文本参数量（从 BF16 文件反推）

公式：$P_{text}\approx S_{BF16,bytes}/2$。

| 模型 | BF16 文件 | 文本参数（估算） | 与 HF total 差异来源 |
|---|---:|---:|---|
| Qwen3.5-0.8B | 1,516,744,736 B | 0.758B | HF total 0.873B；差约 0.115B（视觉 ~0.10B + MTP/其他） |
| Qwen3.5-2B | 3.78 GB（3.52 GiB） | 1.89B | HF 2.274B；视觉 ~0.31B + MTP/其他 |
| Qwen3.5-4B | 8,424,393,632 B | 4.212B | HF 4.660B；视觉 ~0.34B + MTP/其他 |
| Qwen3.5-9B | 17.92 GB（16.69 GiB） | 8.96B | HF 9.653B；视觉 ~0.43B + MTP/其他 |
| Qwen3.5-27B | ≈53.8 GB（估） | 26.9B（估算） | HF 27.78B；视觉 0.45B + MTP/其他 |
| Qwen3.5-35B-A3B | ≈69.3 GB（估） | 34.6B（估算） | HF 35.95B；视觉 0.45B + MTP/router/norm |
| MiniCPM5-15B-A2.5B | 27.97 GiB（30.03 GB） | 15.0B | HF 15.00B；基本一致 |
| R1-Distill 1.5B/7B/8B/14B | 3.32/14.19/14.97/27.52 GiB | 1.78/7.62/8.03/14.77B | 基本与 HF total 一致（无视觉） |

> 更正记录：初稿曾把 Qwen3.5-9B 文本参数写成 8.345B（漏了 untied lm_head 的第二份 1.02B）；正确约 8.96B。Qwen3.5-2B 初稿写 1.76B（误把 3.52 GiB 当十进制 GB）；正确约 1.89B。正文已修正。

### C2 KV cache 每 token

公式（BF16）：$KV_{token}=2\times L_{full}\times H_{kv}\times d_h\times 2$ 字节；Qwen3.5 只对 `full_attention` 层计。

| 模型 | L_full | H_kv | d_h | KV/token | 32K | 128K |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3.5-0.8B/2B | 6 | 2 | 256 | 12 KiB | 384 MiB | 1.5 GiB |
| Qwen3.5-4B/9B | 8 | 4 | 256 | 32 KiB | 1.0 GiB | 4.0 GiB |
| Qwen3.5-27B / 3.6 / 3.8 | 16 | 4 | 256 | 64 KiB | 2.0 GiB | 8.0 GiB |
| Qwen3.5-35B-A3B | 10 | 2 | 256 | 20 KiB | 640 MiB | 2.5 GiB |
| MiniCPM5-15B-A2.5B | 28 | 2 | 128 | 28 KiB | 896 MiB | 3.5 GiB |
| R1-Distill-Qwen-1.5B | 28 | 2 | 128 | 28 KiB | 896 MiB | 3.5 GiB |
| R1-Distill-Qwen-7B | 28 | 4 | 128 | 56 KiB | 1.75 GiB | 7.0 GiB |
| R1-Distill-Llama-8B | 32 | 8 | 128 | 128 KiB | 4.0 GiB | 16.0 GiB |
| R1-Distill-Qwen-14B | 48 | 8 | 128 | 192 KiB | 6.0 GiB | 24.0 GiB |

假设：BF16 K/V；batch=1；无 block 对齐/碎片；不含 MTP/投机模型；Qwen3.5 的线性层不存 KV。Q8_0 为 8.5 bits/elem、FP8 为 8 bits、Q4_0 为 4.5 bits（按 llama.cpp 类型定义，近似）。

### C3 线性注意力状态

公式：每层 FP32 循环状态 $=H_v\times d_k\times d_v\times 4$ 字节；Qwen3.5 的 `linear_num_value_heads` 为 16（0.8B/2B）、32（4B/9B/35B-A3B）、48（27B）；`linear_key_head_dim` 与 `linear_value_head_dim` 均为 128；`mamba_ssm_dtype=float32`。

| 模型 | v_heads | 每层 | 线性层数 | 总状态（1 序列） |
|---|---:|---:|---:|---:|
| Qwen3.5-0.8B/2B | 16 | 1 MiB | 18 | 18 MiB |
| Qwen3.5-4B/9B | 32 | 2 MiB | 24 | 48 MiB |
| Qwen3.5-27B | 48 | 3 MiB | 48 | 144 MiB |
| Qwen3.5-35B-A3B | 32 | 2 MiB | 30 | 60 MiB |
| MiniCPM5 / R1-Distill | — | 0 | 0 | 0 |

未计：卷积状态（约 0.07–0.2 MiB/层）、MTP 状态、batch 复制、对齐开销。**估算；以实际运行时为准。**

### C4 有效 bpw（Q4_K_M，修正后）

公式：$bpw_{eff}=S_{file,bytes}\times 8/P_{text}$。

| 模型 | Q4_K_M 文件 | 文本参数 | 有效 bpw |
|---|---:|---:|---:|
| Qwen3.5-0.8B | 0.496 GiB | 0.758B | 5.62 |
| Qwen3.5-2B | 1.19 GiB | 1.89B | 5.41 |
| Qwen3.5-4B | 2.553 GiB | 4.212B | 5.21 |
| Qwen3.5-9B | 5.29 GiB | 8.96B | 5.07 |
| Qwen3.5-27B | 15.59 GiB | 26.9B | 4.98 |
| Qwen3.5-35B-A3B | 20.50 GiB | 34.6B | 5.08 |
| MiniCPM5-15B-A2.5B | 8.49 GiB | 15.0B | 4.86 |
| R1-Distill-Qwen-1.5B | 1.04 GiB | 1.777B | 5.03 |
| R1-Distill-Qwen-7B | 4.36 GiB | 7.616B | 4.92 |
| R1-Distill-Llama-8B | 4.58 GiB | 8.030B | 4.90 |
| R1-Distill-Qwen-14B | 8.37 GiB | 14.77B | 4.87 |

> 更正记录：初稿把 GiB 直接当十进制 GB 与 B 参数相除，27B/35B 误算为 4.6/4.7 bpw；实际 4.98/5.08。正文已修正。小模型 5.1–5.6 bpw 的结论仍成立。

### C5 官方 GPTQ 的平均位宽

- Qwen3.5-27B-GPTQ-Int4：28.16 GB × 8 ÷ 27.781B = **8.11 bit/参数**（按 HF 总参数；按文本 26.9B 约 8.37 bit）。仅稠密 MLP 被 4-bit 化，attention/线性注意力/embedding/shared/mtp/visual 保持 BF16。
- Qwen3.5-35B-A3B-GPTQ-Int4：22.74 GB × 8 ÷ 35.952B = **5.06 bit/参数**；路由专家占 32.2B，量化为 4-bit 后平均位宽接近 5 bit，合理。
- 对比：全文本全 4-bit 的公式值：27B 26.9B×0.53125B/参数 = 14.29 GB（13.31 GiB）；35B 34.64×0.53125 = 18.40 GB（17.14 GiB）。官方 GPTQ 分别高约 97%/24%，因为保留了非 MLP 层/专家外部分。

### C6 Roofline 与 decode 上界算例

- Llama-3.1-8B Q4_K_M：4.58 GiB = 4.918 GB；官方 decode 71.93 t/s → 有效带宽 ≈ 4.918×71.93 = **354 GB/s**。RTX 4090 峰值约 1008 GB/s；有效约 35%。仅作数量级参考。
- Qwen3.5-4B Q4_K_M：权重 2.553 GiB = 2.742 GB；32K KV 1.0 GiB = 1.074 GB；每 token 读约 3.816 GB；以 354 GB/s 估，上界约 **93 t/s**；128K KV 4.0 GiB，总 7.03 GB → 约 **50 t/s**。
- 这些是“连续满带宽”上界，不是实测；实际受 kernel、采样、CPU/调度、KV 读取效率影响。

### C7 内存预算算例（Qwen3.5-4B）

- 8 GB：Q4_K_M 2.553 + mmproj F16 0.626 + KV 8K 0.25 + 线性状态 0.047 + 运行时 1.0–1.5 = **4.48–4.98 GiB**；32K 时 +0.75 → 5.23–5.73 GiB。纯文本 32K：4.60–5.10 GiB。
- Q8_0：4.175 + 0.626 + 1.0 + 0.047 + 1.2 = **7.05 GiB（32K、带视觉）**；纯文本约 6.42 GiB。
- 24 GB（27B Q4）：15.59 + KV 32K 2.0 + 状态 0.14 + 运行时 1.5 = **19.23 GiB**；128K 时 KV 8.0 → **25.2 GiB**（超过 24 GB，需 Q3 或 KV 量化）。
- 24 GB（35B-A3B Q4）：20.50 + KV 32K 0.625 + 状态 0.06 + 运行时 1.5 = **22.69 GiB**；128K KV 2.5 → **24.56 GiB**（紧）。

### C8 MoE 激活参数估算

- Qwen3.5-35B-A3B：
  - 路由专家：40 层 × 256 × 3 × 2048 × 512 = 32.21B；
  - shared expert：40 × 3 × 2048 × 512 = 0.126B；
  - attention/full+linear：约 1.28B；
  - embedding+lm_head：2 × 248320 × 2048 = 1.017B；
  - 合计约 34.63B（+vision/MTP/router/norm → HF 35.95B）。
  - 激活：每层 8 路由专家 × 3×2048×512 = 25.17M + shared 3.15M + attention 平均约 32M = 60.3M ×40 = 2.41B + lm_head 0.508B（embedding 查表不计整表）≈ **2.92B**；若把 embedding 计入激活参数则约 3.4B。官方称 A3B；本文取“约 3–3.4B”。
- MiniCPM5-15B-A2.5B：
  - 路由专家：27 层 × 160 × 3×2048×512 = 13.59B；
  - 第 0 层 dense MLP 0.05B；attention 约 0.73B（含 gated attention）；embedding+lm_head 0.535B；shared expert 0.085B；合计约 15.0B。
  - 激活官方 2.5B；Q4_K_M 8.49 GiB；每 token 读约 1.4 GiB 权重 + KV（32K 0.875 GiB）≈ 2.3 GiB（均匀路由假设）。

### C9 文件大小换算校验

- 0.8B Q4_K_M 532,517,120 B ÷ 1,073,741,824 = 0.496 GiB；×8÷758,372,368 = 5.62 bpw。
- 4B BF16 8,424,393,632 B ÷ 2 = 4,212,196,816 参数；4B Q4_K_M 2,740,937,888 B → 2.553 GiB。
- 9B BF16 17.92 GB（16.69 GiB）÷ 2 = 8.96B 参数；说明 untied lm_head 的第二份 1.02B 已计入。
- 27B GPTQ 28.16 GB ÷ 1.073741824 = 26.23 GiB；35B GPTQ 22.74 GB = 21.18 GiB。

---

## 3. 关键数字复核与更正记录

| 项目 | 初稿/常见说法 | 复核结果 | 处理 |
|---|---|---|---|
| Qwen3.5-0.8B 命名 | “0.8B = 文本参数” | HF total 0.873B；文本 BF16 0.758B；视觉/MTP 另计 | 正文按“总参数/文本参数”分开；预算含 mmproj |
| Qwen3.5-2B 文本参数 | 1.76B | 1.89B（3.52 GiB BF16） | 已更正 |
| Qwen3.5-9B 文本参数 | 8.345B | 8.96B（untied lm_head 第二份） | 已更正 |
| Qwen3.5-27B BF16 | 53.8 GB（按文本 26.9B） | 约 50.1 GiB；Unsloth 十进制 54 GB | 正文标“≈” |
| Qwen3.5-35B BF16 | 69.3 GB | 约 64.5 GiB；Unsloth 十进制 69 GB | 正文标“≈” |
| Q4_K_M 有效 bpw（27B/35B） | 4.6/4.7 | 4.98/5.08 | 已更正 |
| 27B GPTQ 平均位宽 | 7.7 bit | 8.11 bit（按 HF total）；8.37（按文本） | 已更正 |
| “INT4 = 半字节/参数” | 0.5 B/参数 | 官方 GPTQ 仅 MLP；平均 8.11 bit | 正文强调看 config/文件大小 |
| AutoAWQ 仍可用 | 常见旧教程 | 已弃用；最后测试 Torch 2.6/Transformers 4.51.3 | 正文改为“历史参考” |
| “Q4_K_M 4.9 bpw 通用” | llama.cpp Llama-3.1-8B 表 | Qwen3.5 小模型 5.1–5.6；27B/35B 约 5.0–5.1 | 正文说明不可直接套 |
| Qwen3.8-27B UD-Q2_K_XL 9.27 GiB | 与同架构 3.5/3.6 不同 | 可能是不同动态配方；未核实质量 | 标“†”并提示不要跨代比较 |
| Qwen3.5-27B-GPTQ vs FP8 | “INT4 应比 FP8 小很多” | 28.16 vs 28.75 GB，几乎相同 | 正文解释部分量化 |
| MLC `convert_weight` | 文档/示例有两写法 | 部分版本 `convert_weight`，部分 `convert_weights` | 正文注明以 `--help` 为准 |
| RKNN 量化类型 | “w4a16 普遍支持” | 第三方整理：w4a16 仅 RK3576/RV1126B；w8a16 仅 RK3562；w4a8 暂不支持 | 正文标“以官方文档为准” |
| Qwen3.5 MTP 在 llama.cpp | 直接 `--spec-type draft-mtp` | 方向可用，但内置/外部 draft 加载方式随版本 | 正文注明以 `--help`/示例为准 |
| DSpark 60–85% | 独立解读站点 | 论文口径：相对 MTP-1、匹配吞吐、DeepSeek-V4 线上 | 正文标论文/厂商条件 |
| DSpark 归属 | “DeepSeek 方案” | arXiv 2607.05147 作者含 DeepSeek 研究者，论文称部署在 DeepSeek-V4 | 正文只引用论文/vLLM/官方；独立站点不作依据 |

---

## 4. 待核实/不确定项（与正文 §9 对应）

1. **Qwen3.5-27B/35B 的 BF16 单文件大小**：Unsloth 仓库 BF16 为目录/未列单文件；正文为参数 ×2 估算；未用官方 BF16 文件核对。
2. **Qwen3.5-35B-A3B 激活参数**：官方只给 “A3B”；本文 2.9–3.4B 为公式估算；实际随路由、lm_head/embedding 计入方式变化。
3. **Qwen3.5-9B 线性层/文本参数精确值**：8.96B 由 BF16 文件反推，未从 safetensors 逐张量求和；可能含少量 MTP。
4. **KV/线性状态实际运行时内存**：vLLM/llama.cpp 的状态 dtype、对齐、按 batch 复制、MTP/投机模型、视觉编码器未计入；需在目标版本实测。
5. **Qwen3.5 线性注意力的状态精度**：config 写 `mamba_ssm_dtype=float32`；实际框架可能存 FP32/BF16；本文按 FP32 计算，属保守估算。
6. **R1-Distill 实际上下文**：config `max_position_embeddings=131072`；原始 Qwen2.5-Math 底座常用 32K，实际可用长度/外推能力需查模型卡/实测；表中 32K/128K 为几何 KV，不代表模型能用 128K。
7. **DSpark/DFlash 归属**：DSpark 论文作者含 DeepSeek 研究者，论文称部署在 DeepSeek-V4；DFlash 是 Z-Lab（Jian Chen/Yesheng Liang/Zhijian Liu）的 ICML 2026 论文，不是 DeepSeek 官方方案；DFlash2 为后续变体，归属/细节待核实。
8. **Qwen3.8-27B UD-Q2_K_XL 9.27 GiB**：与 Qwen3.5/3.6 同架构但更小；原因未核实（配方/版本/是否不同层精度）；不得据此比较 Q2 质量。
9. **官方 Qwen3.5 GPTQ-Int4 的运行时性能**：仅确认文件大小/config；vLLM 对混合线性注意力 + GPTQ 的 kernel 路径/吞吐未实测。
10. **RKNN `quantized_dtype` 列表**：第三方 2026-10 整理；官方 Toolkit2 文档随版本变化；RKLLM 与 RKNN 的 W4A16 支持平台不同；需按所用版本核对。
11. **Gemma 4 QAT mobile wNa8o8**：模型卡描述“2-bit decoding layers/optimized KV/static activations”，无逐层配置/质量表；未实测。
12. **Gemma 4 QAT 的 Q4_0 GGUF 是否可与 Q4_K_M 互换**：模型卡/官方未承诺等价；正文按“不要二次压网格”建议，需实测验证。
13. **DFlash2/DSpine**：llama.cpp/vLLM 文档与模型变体命名支持其存在；未找到/未读完对应论文；架构/端侧收益待核实。
14. **DFly/LiLiCorr**：vLLM 2026 列出；细节未核实；FLy 为有损；使用前读文档。
15. **DSpark 的独立复现**：60–85% 为 DeepSeek-V4 生产环境/论文口径；MiniCPM5 的 DSpark 是官方配套，但端侧加速比未独立复核。
16. **AutoRound/ModelOpt 的 QAD 数字**：作者/厂商实验条件（Qwen3-8B W2A16G64、Qwen3.6-35B-A3B NVFP4 等）；未复现；不应外推。
17. **KleidiBench 结论**：第三方单硬件（Neoverse N2 4 vCPU）、单 llama.cpp revision；方向可参考，倍率需自测。
18. **吞吐数据**：RKLLM/Unsloth/MiniCPM5 均为厂商/第三方口径；llama.cpp 官方表为参考；本文未在目标设备复测。
19. **命令兼容性**：llama.cpp 的 `--spec-type`、`--n-cpu-moe`、`--fit` 参数随版本演化；GPTQModel 8.0 API 将有 breaking change；AutoRound 0.17.0 的 CLI/格式可能变化；执行前先 `--help`。
20. **权重/激活的“不可量化”清单**：embedding/lm_head/attention/shared/visual/mtp/linear state 的保护建议有官方/论文证据；但“首末层更敏感”是工程经验，需用 `--dkl-probe` 和任务评估验证，不是绝对规律。
21. **许可证**：Qwen3.5/3.6/3.8、Gemma 4、MiniCPM5 为 Apache-2.0；DeepSeek-R1-Distill 为 MIT；蒸馏/剪枝/再分发需核对教师/学生许可证与归属；本文非法律意见。

---

## 5. 自查清单

### 5.1 链接

- [x] 官方模型卡/config/GPTQ/FP8 仓库链接已列（S1–S36）。
- [x] llama.cpp quantize/imatrix/server/perplexity/gguf-split/CMakeLists 链接已列（S37–S42）。
- [x] vLLM 量化/KV/投机/llm-compressor/bnb 链接已列（S46–S51）。
- [x] GPTQModel/AutoAWQ/AutoRound/OpenVINO/ModelOpt/MLC/RKLLM/RKNN 链接已列（S53–S64）。
- [x] 论文链接已列（P1–P32）；SparseGPT 使用正确 ID 2301.00774；HQQ 以官方博客/仓库为准。
- [x] 失败的 `llm.mlc.ai/docs/deploy/quantization.html` 未使用；改用 `compilation/configure_quantization.html`。
- [x] `llm.mlc.ai` 文档可访问；RKLLM/OpenVINO 页面可访问。
- [ ] 所有链接在 2026-12-29 之后可能变化；发布前建议再跑一次链接检查（本次为人工核对）。

### 5.2 数字

- [x] 文件大小全部由 HF API 字节数或官方模型卡换算；单位 GiB 已注明。
- [x] 参数计数来自 `safetensors.total` 或 BF16 文件字节/2；差异已说明。
- [x] KV/状态公式与假设已写明；标“估算”。
- [x] 论文数字/厂商数字/第三方实测已区分；未把第三方当官方。
- [x] 更正记录：9B/2B 文本参数、27B/35B 有效 bpw、27B GPTQ 平均位宽已修正。
- [x] 25% SliceGPT、40× Minitron、50% REAP、6.5× EAGLE-3、60–85% DSpark、>6× DFlash 等均标来源/条件。

### 5.3 命令

- [x] llama.cpp 转换/量化/imatrix/mmproj/split/server/spec 参数依据 2026-12 官方 README。
- [x] llama.cpp `--spec-type` 的选项名逐字来自 server README；MTP/DFlash2/DSpine 的用法标注“以版本为准”。
- [x] GPTQModel API 依据 2026-12 官方 quantization-guide（`src=`/`dst=`/`CalibrationConfig`/`BATCH`）。
- [x] llm-compressor W4A16/FP8/KV 依据 vLLM 文档；Qwen3.5 的 attention 类名适配已提示。
- [x] AutoRound CLI/API 依据仓库 README；GGUF 导出格式名 `gguf:q4_k_m` 来自其支持格式列表。
- [x] OpenVINO CLI 参数逐字来自官方文档（`--weight-format`/`--quant-mode`/`--ratio`/`--awq` 等）。
- [x] MLC 命令注明 `convert_weight`/`convert_weights` 版本差异。
- [x] RKLLM API 为示意；已注明以仓库示例为准；未编造不存在的参数。
- [x] vLLM Qwen3.5 命令来自模型卡；MTP/DSpark 来自模型卡/vLLM 文档。
- [x] `llama-perplexity` 的 `--kl-divergence-base`/`--kl-divergence` 来自官方 README。

### 5.4 许可证

- [x] Qwen3.5/3.6/3.8：Apache-2.0（HF API 核对）。
- [x] Gemma 4 / Gemma 4 QAT：Apache-2.0（模型卡/API 核对）。
- [x] MiniCPM5-15B-A2.5B：Apache-2.0（模型卡/API 核对）。
- [x] DeepSeek-R1-Distill：MIT（模型卡/API 核对）。
- [x] 正文未声称“剪枝/蒸馏模型自动继承许可证”；提示核对。

---

## 6. 给主笔的结论摘要（5–8 条）

1. **Qwen3.5 混合线性注意力是 2026 端侧最重要的架构变量**：KV 降到 1/4（0.8B/2B 12 KiB/token，4B/9B 32 KiB/token，27B 64 KiB/token，35B-A3B 20 KiB/token），另有 18–144 MiB/序列的 FP32 状态估算；没有框架支持就吃不到这个红利。
2. **“INT4 文件”不等于“16-bit 的 1/4”**：Qwen3.5-27B-GPTQ-Int4 只量化 MLP，文件 28.16 GB≈FP8 28.75 GB，平均 8.1 bit；35B-A3B 只量化路由专家，22.74 GB，平均 5.1 bit。所有端侧预算要以实际文件/config 为准。
3. **小模型 Q4_K_M 实际 5.1–5.6 bpw**（embedding/lm_head 占大头）；27B/35B 约 5.0–5.1。Q4_K_M 不是 4.9 bpw 的通用公式，也不是所有硬件的速度最优（Arm 上 Q8_0+KleidiAI 可反超）。
4. **MoE 用内存换带宽**：35B-A3B Q4 20.5 GiB 但每 token 权重读取约 2–3 GiB；27B 稠密 Q4 15.6 GiB 但 32K 时每 token 读约 17 GiB；端侧选 MoE 要先确认总内存与路由/卸载。
5. **格式支持决定 NPU 上限**：RKLLM v2.0.0 在 RK3588 支持 W8A8/W4A8/W4A16；RKNN 的 w4a16/w8a16 支持平台不同；vLLM 会静默回退；OpenVINO 有 INT4/INT8/FP8/NVFP4 多种模式。
6. **投机解码端侧首选原生 MTP**（Qwen3.5、Gemma 4）；EAGLE-3/DSpark/DFlash 在 GPU 上更强，但端侧需评估 draft 内存/接受率；量化后要调小 `num_speculative_tokens`；n-gram/suffix 是零成本补充。
7. **剪枝不是端侧第一步**：原生小模型通常更稳；Minitron 需教师/重训；SparseGPT/Wanda/2:4 在通用 CPU/NPU 无加速；REAP 对大 MoE 有价值但对 15B-A2.5B 小 MoE 需单测。
8. **质量评估用组合指标**：PPL 仅同 tokenizer 相对比较；KLD 要看尾部；任务/工具/JSON/长上下文/多模态与性能分开测；校准集不能泄漏；最终以目标硬件复测为准。

---

*本事实记录与 `03-量化压缩与加速.md`、`sources-compression.md` 配套；更正/待核实项已同步到正文 §9。*
