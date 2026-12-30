# 事实核验记录 · 领域化训练、蒸馏与数据工程

> 对应报告：`01-调研资料/02-领域训练与蒸馏.md` ｜ 核验日期：2026-12-29 ｜ 所有链接访问日期：2026-12-29
> 目的：把报告里的“官方公布 / 论文结论 / 厂商自报 / 工程估算”逐条拆开，方便复核、纠错和后续更新。
> 置信度：**高**＝一级来源原文可复核；**中**＝来源为官方但存在口径/版本歧义，或需二次解释；**低**＝二手/推断/未复核。
> 类型：`官方`、`论文`、`厂商`、`估算`。

## 0. 核验方法

1. 模型与配置：直接读取 Hugging Face 模型卡、`config.json`、`tokenizer_config.json`；版本/发布日期从 `06-来源存档/hf_metadata_2026-12-29.json` 查询。
2. 训练方法：优先官方框架的 Best Practices/示例；论文结论只从 arXiv 摘要页核对，不凭记忆写数字。
3. 价格：读取 DeepSeek API 定价页与 RunPod 定价页（RunPod 页面标注更新于 2026-12-15）。
4. 算力/成本：先用公式手算，再用 Python 复算（见第 8 节）；报告中的显存/吞吐区间均为工程估算，已在正文标注。
5. 发现冲突时：保留两种说法并标注“待核实”，不强行二选一。

---

## 1. 模型事实

| ID | 事实/结论 | 值 | 来源 | 类型 | 置信度 | 备注 |
|---|---|---|---|---|---|---|
| M-01 | Qwen3.5 开放尺寸 | 0.8B、2B、4B、9B、27B、35B-A3B、122B-A10B、397B-A17B；另有 Base 版 | [Qwen3.5 合集](https://huggingface.co/collections/Qwen/qwen35)、HF 元数据快照 | 官方 | 高 | 2026-02 起发布；小尺寸是端侧重点 |
| M-02 | Qwen3.5 许可 | Apache-2.0 | [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) 等模型卡 | 官方 | 高 | 各尺寸独立模型卡均标 Apache-2.0 |
| M-03 | Qwen3.5-4B 上下文 | 原生 262,144；可扩展至 1,010,000 | [Qwen3.5-4B 模型卡](https://huggingface.co/Qwen/Qwen3.5-4B) | 官方 | 高（声明）/中（实测） | 扩展能力未独立实测；config 的 `max_position_embeddings` 为 262,144 |
| M-04 | Qwen3.5-4B 参数量 | 模型卡：4B；HF Base 页面：5B params（含视觉塔）；第三方有 4.66B 说法 | [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B)、[Base](https://huggingface.co/Qwen/Qwen3.5-4B-Base) | 官方 | 中 | **口径冲突**；显存预算建议按 5B 量级留余量 |
| M-05 | Qwen3.5-4B 架构 | 32 层；hidden 2560；MLP 9216；词表 248,320；3 层 linear_attention + 1 层 full_attention 交替；视觉塔 24 层、hidden 1024 | [config.json](https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/config.json) | 官方 | 高 | `full_attention_interval: 4` |
| M-06 | Qwen3.5-9B/0.8B/27B/35B-A3B 结构 | 9B：32 层、hidden 4096；0.8B：24 层、hidden 1024；27B：64 层、hidden 5120；35B-A3B：40 层、256 专家、每 token 取 8、hidden 2048 | 各自 config.json | 官方 | 高 | 35B-A3B 的 `router_aux_loss_coef` 默认 0.001 |
| M-07 | Qwen3.5 是多模态模型 | 全系 image-text-to-text；dense 用 `Qwen3_5ForConditionalGeneration`，MoE 用 `Qwen3_5MoeForConditionalGeneration`；早期融合视觉塔 | 模型卡、config、[Axolotl Qwen3.5](https://docs.axolotl.ai/docs/models/qwen3.5.html) | 官方 | 高 | 纯文本训练也要按 VL 架构加载并冻结视觉塔 |
| M-08 | Qwen3.5-4B-Base 的用途 | 用于微调、in-context learning、研发；控制 token 已训练，官方模板可做高效 LoRA，无需微调 embedding | [Qwen3.5-4B-Base](https://huggingface.co/Qwen/Qwen3.5-4B-Base) | 官方 | 高 | 词表 248,320，扩 embedding 成本高 |
| M-09 | Qwen3.5 chat template | assistant 支持 `reasoning_content` 与 `content`；`enable_thinking` 控制思考；system 不能含图像/视频；图像/视频/音频有特殊 token | [tokenizer_config.json](https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/tokenizer_config.json) | 官方 | 高 | 具体 token 串以该文件为准；不要手写模板 |
| M-10 | Qwen3.5 4B 是否支持音频 | 4B 模型卡标 image-text-to-text；tokenizer 有音频特殊 token | 模型卡 + tokenizer_config | 官方 | 中 | **不要假设 4B 支持音频输入**；音频用 Qwen3-Omni/ASR/TTS，待核实具体清单 |
| M-11 | Qwen3.5 发布时间 | 397B：2026-02-16；27B/35B-A3B/122B-A10B：2026-02-24；9B Base：2026-02-26；9B：2026-02-27；4B Base：2026-02-27；4B：2026-02-27；2B、0.8B：2026-02-28 | HF 元数据快照 | 官方（元数据） | 高 | 以 `createdAt` 为准 |
| M-12 | Qwen3.5-4B 官方基准（自报） | MMLU-Pro 79.1；IFEval 89.8；AA-LCR 57.0；LiveCodeBench v6 55.8；9B 分别为 82.5/91.5/63.0/65.6 | [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) | 厂商 | 中 | 厂商自报，未独立复现 |
| M-13 | DeepSeek-R1 规模/许可 | 671B 总参、37B 激活；128K 上下文；MIT | [R1 模型卡](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B) | 官方 | 高 | R1-Zero 纯 RL；R1 冷启动+RL |
| M-14 | R1 蒸馏系列 | 1.5B/7B/8B/14B/32B/70B；Qwen 版本基于 Qwen2.5 系列；Qwen 蒸馏用约 800k 条 R1 样本 | [R1 模型卡](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B) | 官方 | 高 | 序列级蒸馏；MIT 允许蒸馏 |
| M-15 | R1-0528 升级 | AIME 2025 70.0→87.5；平均每题 12K→23K tokens；支持 system prompt；不再必须强制 `<think>\n` | [R1-0528-Qwen3-8B](https://huggingface.co/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B) | 官方 | 高 | 同时降低幻觉、增强函数调用 |
| M-16 | R1-0528-Qwen3-8B | 把 R1-0528 的 CoT 蒸到 Qwen3-8B Base；AIME 2024 86.0（Qwen3-8B 76.0，Qwen3-235B-A22B 85.7）；tokenizer 与 R1-0528 相同 | 同上 | 官方 | 高 | 架构同 Qwen3-8B，但必须用其仓库配置 |
| M-17 | R1 使用建议 | 温度 0.5–0.7（推荐 0.6）；R1 不建议 system prompt、所有指令放 user；R1-0528 起支持 system prompt | [R1 模型卡](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B)、[R1-0528](https://huggingface.co/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B) | 官方 | 高 | 推理建议，不是训练硬约束 |
| M-18 | DeepSeek API 价格 | V4.1-Flash：峰值输入 $0.30/M（cache miss）、输出 $1.20/M；V4-Pro：$1.32/M、$3.96/M；cache hit 更低；非峰值半价；1M 输入、最大 384K 输出；V4.1-Flash 支持视觉、V4-Pro 不支持 | [DeepSeek 定价](https://api-docs.deepseek.com/quick_start/pricing) | 官方 | 高 | 峰值时段 UTC 周一至周五 01:00–04:00、06:00–10:00，中国节假日除外 |
| M-19 | Qwen3.5 官方平台的数据建议 | CPT 约 1,000 万 tokens；SFT 约 1,000 条；DPO 约 100 组；CPT 仅全参；SFT/DPO 支持 LoRA 与全参；推荐 CPT→SFT→DPO；多数任务从 SFT 开始 | [千问AI平台·微调概览](https://platform.qianwenai.com/docs/developer-guides/fine-tuning/overview) | 官方 | 高 | 是“平台建议下限”，不是论文结论 |

---

## 2. 数据工程事实

| ID | 事实/结论 | 值 | 来源 | 类型 | 置信度 | 备注 |
|---|---|---|---|---|---|---|
| D-01 | LIMA 的数据量 | 约 1,000 条高质量样本；无 RLHF | [LIMA](https://arxiv.org/abs/2305.11206) | 论文 | 高 | 摘要/论文；具体条数常被写为 1,030，报告按“约 1,000”处理 |
| D-02 | Self-Instruct | 175 条种子任务；约 52k 条指令；过滤后生成数据 | [Self-Instruct](https://arxiv.org/abs/2212.10560) | 论文 | 高 | 摘要/论文 |
| D-03 | AlpaGasus | 从 52k 指令筛选到约 9k；效果优于全量 Alpaca | [AlpaGasus](https://arxiv.org/abs/2307.08701) | 论文 | 高 | 摘要 |
| D-04 | Tulu 3 SFT 混合规模 | HF 标注 100K–1M 条；许可 ODC-BY | [tulu-3-sft-mixture](https://huggingface.co/datasets/allenai/tulu-3-sft-mixture) | 官方 | 高 | 论文中的精确子集数字本报告未逐一引用 |
| D-05 | FineWeb 许可 | ODC-By | [FineWeb 数据集卡](https://huggingface.co/datasets/HuggingFaceFW/fineweb) | 官方 | 高 | 卡片显示 `License: odc-by` |
| D-06 | Dolma 许可与规模 | ODC-BY；约 3T tokens；v1.7 约 2.3T tokens（按采样后约 1.715T 用于训练） | [Dolma 数据集卡](https://huggingface.co/datasets/allenai/dolma) | 官方 | 高 | 卡片明确“License: odc-by”；原文“3 trillion tokens” |
| D-07 | 去重的作用 | MinHash 去重可减少逐字记忆、改善泛化 | [Deduplicating Training Data](https://arxiv.org/abs/2107.06499) | 论文 | 高 | 论文摘要/结论 |
| D-08 | FineWeb 的清洗/去重 | 大规模网页语料；使用质量过滤与 MinHash 去重 | [FineWeb](https://arxiv.org/abs/2406.17557) | 论文 | 高 | 报告只引用方法类别，未引用具体阈值 |
| D-09 | Gopher 质量过滤 | 规则类过滤（长度、符号、停用词、重复等）用于预训练语料 | [Gopher](https://arxiv.org/abs/2112.11446) | 论文 | 高 | 报告未给具体阈值，要求按样本调 |
| D-10 | Tulu 3 去污染 | 对评测集做大量去污染；同时使用开发集与未见评测集 | [Tulu 3](https://arxiv.org/abs/2411.15124) | 论文 | 高 | 摘要与目录 |
| D-11 | Qwen 平台的数据格式 | SFT：messages；DPO：messages+chosen+rejected；CPT：text；视觉：content 数组含 image/video；验证集默认抽 10% | [千问AI平台](https://platform.qianwenai.com/docs/developer-guides/fine-tuning/overview) | 官方 | 高 | 平台侧规范 |
| D-12 | 合成数据占比建议 | 报告给出“SFT 合成 ≤30–50%、保留 ≥30% 真实/人工”的工程建议 | 无单一论文出处 | 估算 | 低 | **经验法则**，不是论文定值；需按任务验证 |
| D-13 | CPT token 规模建议 | 报告给出 10M 入门、0.1B–1B+ 稳健、1B–10B 新语言/代码 | 官方下限 + 工程经验 | 估算 | 低-中 | 10M 来自 Qwen 平台；其余为经验区间，需实测 |
| D-14 | 回放比例建议 | 5–15%（按 token），掉点明显时加到 20–30% | 工程经验；论文只证明 replay 有效 | 估算 | 低-中 | 论文未给通用比例；不要当成定值 |
| D-15 | PII 工具 | Presidio 支持自定义 recognizer、analyzer/anonymizer | [Presidio](https://microsoft.github.io/presidio/) | 官方 | 高 | 中文 PII 需自定义/补 NER |
| D-16 | MinHash 实现 | `datasketch` 提供 MinHash/LSH；`text-dedup` 提供 MinHash/SimHash 管线 | [datasketch](https://github.com/ekzhu/datasketch)、[text-dedup](https://github.com/ChenghaoMou/text-dedup) | 官方（工具） | 高 | 阈值需按数据调 |

---

## 3. 训练方法事实

| ID | 事实/结论 | 值 | 来源 | 类型 | 置信度 | 备注 |
|---|---|---|---|---|---|---|
| T-01 | Qwen3.5 bf16 LoRA 显存 | 0.8B 3GB；2B 5GB；4B 10GB；9B 22GB；27B 56GB；35B-A3B 74GB；122B-A10B 256GB | [Unsloth](https://unsloth.ai/docs/models/qwen3.5/fine-tune) | 厂商 | 中 | 未注明序列长度，按短序列理解；长序列更高 |
| T-02 | Qwen3.5 不推荐 QLoRA | Unsloth：“not recommended to do QLoRA (4-bit) training on Qwen3.5, no matter MoE or dense, due to higher than normal quantization differences” | 同上 | 厂商 | 中 | 与 Axolotl 提供 QLoRA 配置存在冲突；建议 bf16 对照 |
| T-03 | Qwen3.5 全参显存 | Unsloth：“FFT will use 4x more VRAM” | 同上 | 厂商 | 中 | 与 16 bytes/param 公式有差异；公式更保守 |
| T-04 | Qwen3.5 推理数据混合 | 若要保留推理能力，推理样本至少约 75%，与直接回答混合；否则可完全不用 | 同上 | 厂商 | 中 | 经验建议，不是论文定值 |
| T-05 | Qwen3.5-4B LoRA 训练示例 | 4×20GiB；演示数据约 3,500 条；训练约 12 分钟；lr 1e-4；r=8；alpha=32；target all-linear；1 epoch；max_len 2048 | [ms-swift](https://swift.readthedocs.io/en/v4.1/BestPractices/Qwen3_5-Best-Practice.html) | 厂商 | 中 | 演示数据不是生产数据；时间随数据量/序列变化 |
| T-06 | Qwen3.5-2B GRPO（GSM8K） | 基线 0.7597；50 步 0.7885 | 同上 | 厂商 | 中 | `enable_thinking false`；4 卡（文档未给出该 GRPO 示例的显存） |
| T-07 | Qwen3.5-2B GKD（9B 教师） | 基线 0.7597；100 步 0.7968；200 步 0.8188；300 步 0.8332 | 同上 | 厂商 | 中 | gkd_logits_topk 64；lmbda 1；beta 0.5；LoRA |
| T-08 | Qwen3.5-35B-A3B GRPO | AIME-2025 43.33→53.33（20/40 步）；MATH-500 92.40→96.60（40 步） | 同上 | 厂商 | 中 | Megatron；DAPO-Math-17k |
| T-09 | Axolotl Qwen3.5 显存 | 27B 文本 QLoRA 约 47GiB；27B 文本 FFT（冻结视觉）约 53GiB；9B 视觉 FFT 约 61GiB | [Axolotl](https://docs.axolotl.ai/docs/models/qwen3.5.html) | 厂商 | 中 | 说明 27B QLoRA 不是 24GB 能轻松做的 |
| T-10 | Qwen3.5 GDN LoRA 模块 | 文档列出 `linear_attn.in_proj_qkv`、`linear_attn.in_proj_z`、`linear_attn.out_proj` | 同上 | 厂商 | 中 | 版本相关；`all-linear` 更稳；ms-swift FP8 文档提到 in_proj_qkvz/in_proj_ba |
| T-11 | Qwen3.5 transformers 后端 packing | GatedDeltaNet 不支持 packing/padding_free；建议 `group_by_length`；Megatron 支持 packing | [ms-swift](https://swift.readthedocs.io/en/v4.1/BestPractices/Qwen3_5-Best-Practice.html) | 厂商 | 高 | 影响 SFT 吞吐与数据组织 |
| T-12 | Axolotl packing 要求 | `sample_packing: true` 需 flash-linear-attention；视觉配置默认 false | [Axolotl](https://docs.axolotl.ai/docs/models/qwen3.5.html) | 厂商 | 高 | 安装 FLA 0.5.2 的说明 |
| T-13 | NeMo RL Qwen3.5 配方 | 9B GRPO 1n8g；35B-A3B 2n8g；397B 32n8g；推理 `max_new_tokens ≥ 8192`；文本训练冻结视觉；AutoModel 后端在 Qwen3.5 RL 配方中把 `router_aux_loss_coef` 置 0（默认 0.001 会注入 MoE 负载均衡梯度，官方已修） | [NeMo RL](https://docs.nvidia.com/nemo/rl/guides/models/qwen/qwen3-5) | 厂商 | 高 | 大模型 RL 的硬件/长度约束 |
| T-14 | LoRA Without Regret | 全线性层；SFT rank 256；RL rank 1–32；lr 约全参 10×（例：LoRA 2e-4 vs 全参 1e-6）；有效 batch <32；约 67% 算力 | [TRL](https://huggingface.co/docs/trl/main/en/lora_without_regret)、[Thinking Machines](https://thinkingmachines.ai/blog/lora/) | 厂商/研究 | 中 | 基于其特定实验设置；与 LoRA Learns Less 的 CPT 结论不矛盾 |
| T-15 | LoRA Learns Less | 代码/数学 CPT 20B tokens：LoRA 明显弱于全参，但更少遗忘；全参学到的扰动秩高 10–100× | [LoRA Learns Less](https://arxiv.org/abs/2405.09673) | 论文 | 高 | 报告据此区分“SFT LoRA”与“CPT LoRA” |
| T-16 | 持续预训练策略 | LR re-warming + re-decaying + replay 可追平重训；405M 和 10B 模型验证 | [Simple and Scalable Strategies](https://arxiv.org/abs/2403.08763) | 论文 | 高 | 未给固定回放比例；报告的比例是工程估算 |
| T-17 | GKD 参数 | `lmbda`：学生自生成比例（1=on-policy）；`seq_kd`：序列级 KD；`beta`：JSD 插值（0≈forward KL，1≈reverse KL） | [TRL GKD](https://huggingface.co/docs/trl/main/en/gkd_trainer)、[论文](https://arxiv.org/abs/2306.13649) | 官方/论文 | 高 | TRL v1.20 在 `trl.experimental.gkd` |
| T-18 | 偏好方法 | DPO 用成对数据；KTO 非成对；ORPO 单阶段无参考；SimPO 参考无关、长度归一化；GRPO 用组内相对优势 | 各论文 | 论文 | 高 | 详见报告 3.7 |
| T-19 | DPO 默认超参示例 | LLaMA-Factory 官方 DPO 示例：`pref_beta: 0.1`、`pref_loss: sigmoid`、lr 5e-6、3 epoch | [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory/blob/main/examples/train_lora/qwen3_lora_dpo.yaml) | 厂商 | 高 | 只是示例，不是普适最优 |
| T-20 | GRPO 默认 KL | TRL 文档：相比 DeepSeekMath 原始公式，TRL 默认 `beta=0.0`（不启用 KL），并解释动机 | [TRL GRPO](https://huggingface.co/docs/trl/main/en/grpo_trainer) | 官方 | 高 | 实现差异，需按版本确认 |
| T-21 | 生成预算 | Qwen3.5 长推理 GRPO 需 `max_new_tokens ≥ 8192`；否则 CoT 可能被截断 | [NeMo RL](https://docs.nvidia.com/nemo/rl/guides/models/qwen/qwen3-5) | 厂商 | 高 | 报告引用为工程提醒 |
| T-22 | 量化后视觉掉点 | 报告称视觉塔量化掉点通常更明显；需单独测 | 无直接来源 | 估算 | 低 | **待核实**；应实测，不应作为定论 |
| T-23 | 词表扩展 | Qwen3.5-4B 词表 248,320；4B tied embedding 约 1.27GB（248,320×2560×2 bytes） | 计算基于 config | 估算 | 高（算术） | 实际 embedding 是否 tied 以 config 为准（4B `tie_word_embeddings: true`） |
| T-24 | 模型合并 | TIES/DARE/SLERP 可用于多任务/修复；不适合替代数据混合 | [TIES](https://arxiv.org/abs/2306.01708)、[DARE](https://arxiv.org/abs/2311.03099) | 论文 | 高 | 合并后需逐任务回归 |

---

## 4. 框架事实

| ID | 事实/结论 | 来源 | 置信度 | 备注 |
|---|---|---|---|---|
| F-01 | LLaMA-Factory 支持 QLoRA 2–8bit、SFT/CPT/DPO/KTO/ORPO/SimPO/PPO/RM | [README](https://github.com/hiyouga/LLaMA-Factory) | 高 | 模型表未列 Qwen3.5 |
| F-02 | LLaMA-Factory 官方 QLoRA 示例用 4-bit bnb、rank 8、target all、lr 1e-4、3 epoch、bs1/ga8、cutoff 2048 | [YAML](https://github.com/hiyouga/LLaMA-Factory/blob/main/examples/train_qlora/qwen3_lora_sft_otfq.yaml) | 高 | 示例是 Qwen3-4B-Instruct-2507 |
| F-03 | 合并 LoRA 时不要用量化模型或 `quantization_bit` | [examples README](https://github.com/hiyouga/LLaMA-Factory/blob/main/examples/README.md) | 高 | 重要坑 |
| F-04 | ms-swift 有 Qwen3.5 官方 Best Practices，含 SFT/GRPO/GKD/Megatron | [文档](https://swift.readthedocs.io/en/v4.1/BestPractices/Qwen3_5-Best-Practice.html) | 高 | 依赖 transformers v5/flash-linear-attention 等 |
| F-05 | Unsloth 支持 Qwen3.5 0.8B–122B，含视觉/文本/RL；不推荐 QLoRA | [文档](https://unsloth.ai/docs/models/qwen3.5/fine-tune) | 高 | 厂商自报速度/显存 |
| F-06 | Axolotl 有 Qwen3.5 专门页面，含 9B/27B/35B-A3B/122B 配置 | [文档](https://docs.axolotl.ai/docs/models/qwen3.5.html) | 高 | 27B QLoRA 47GiB |
| F-07 | TRL 版本 v1.20.0；GKD 在 `trl.experimental.gkd` | [TRL](https://huggingface.co/docs/trl/main/en/index)、[GKD](https://huggingface.co/docs/trl/main/en/gkd_trainer) | 高 | main 版本需源码安装；API 可能变动 |
| F-08 | PEFT 的 `target_modules="all-linear"` 可做 QLoRA 风格全线性层适配 | [PEFT](https://huggingface.co/docs/peft/main/en/developer_guides/lora) | 高 | 默认 q/v 往往不够 |
| F-09 | DeepSpeed ZeRO 可把模型状态内存降最多 8×（官方口径） | [DeepSpeed](https://www.deepspeed.ai/training/) | 高 | 历史口径，具体取决于配置 |
| F-10 | Megatron-LM 支持 TP/PP/DP/EP/CP、FP16/BF16/FP8/FP4；Megatron Bridge 做 HF 转换 | [README](https://github.com/NVIDIA/Megatron-LM) | 高 | 学习曲线陡 |
| F-11 | torchtune 已停止活跃维护（2025 年） | [README](https://github.com/pytorch/torchtune) | 高 | 新项目不建议作为主框架 |
| F-12 | verl 已迁移到 verl-project；支持 Qwen3.5、FSDP2/Megatron、vLLM/SGLang、GRPO/PPO/DAPO/GSPO | [README](https://github.com/verl-project/verl) | 高 | Ray 生态 |
| F-13 | OpenRLHF 采用 Ray+vLLM+DeepSpeed；支持 PPO/GRPO/REINFORCE++/RLOO、多轮、VLM RLHF；生成约占 80% 时间 | [README](https://github.com/OpenRLHF/OpenRLHF) | 高 | 依赖较重 |
| F-14 | NVIDIA NeMo RL 有 Qwen3.5 官方 GRPO 配方 | [文档](https://docs.nvidia.com/nemo/rl/guides/models/qwen/qwen3-5) | 高 | 9B/35B-A3B/397B |
| F-15 | LLaMA-Factory 主 README 未列 Qwen3.5；仓库有 `qwen3_5` 模板/KTransformers 示例 | README、检索结果 | 中 | **待核实**，使用前查安装版本 |

---

## 5. 价格、显存与成本复算

### 5.1 显存公式

```
全参（bf16 + Adam f32）: 2(权重) + 2(梯度) + 4(master) + 4(m) + 4(v) = 16 bytes/param
8-bit Adam: 约 12 bytes/param
LoRA: 2 bytes/param(基座) + 可训练参数 × 16 + 激活
QLoRA: 0.5–0.6 bytes/param(基座) + adapter + 激活
激活粗略: batch × seq × hidden × layers × 2 bytes × k
```

**复算示例（仅隐藏状态，忽略 FFN/注意力/重算）**：
- Qwen3.5-4B：seq=4096、batch=1：`4096 × 2560 × 32 × 2 bytes ≈ 671MB`。这只是一层 hidden 的累加量级，实际激活（FFN 中间态、注意力 score、checkpoint 重算）通常是它的数倍，报告按 2–5GB 量级估算。
- Qwen3.5-4B 全参：`4e9 × 16 = 64GB`；加 4–8GB 激活 ≈ 68–72GB。
- Qwen3.5-9B 全参：`9e9 × 16 = 144GB`；加 6–12GB ≈ 150–156GB。
- Qwen3.5-27B 全参：`27e9 × 16 = 432GB`；加 10–20GB ≈ 442–452GB。
- Qwen3.5-2B 全参：`2e9 × 16 = 32GB`；加 3–5GB ≈ 35–37GB。
- Qwen3.5-0.8B 全参：`0.8e9 × 16 = 12.8GB`；加 2–4GB ≈ 15–17GB。
- 注意：这些是“参数+优化器状态+粗略激活”的保守估算；实际用 8-bit Adam、ZeRO-3/FSDP、激活卸载可降低；使用 16-bit Adam/更大 batch 会更高。**与 Unsloth 的“4× LoRA”经验值有差异**，报告同时保留两者。

### 5.2 时间/成本公式与 1B tokens 复算

```
小时 = tokens / (tokens_per_s_per_gpu × 3600 × gpus)
费用 = 小时 × 每 GPU 小时单价
```
RunPod 价格（2026-12-15 官方页）：4090 $0.89/h；A100 PCIe 80GB $2.09/h；A100 SXM $2.19/h；H100 PCIe $2.89/h；H100 SXM $4.39/h；L40S 48GB $1.09/h；A6000 48GB $0.69/h。

以 1B tokens、单卡计算（**工程估算**，有效吞吐为报告假设）：
- 0.8B，3k–6k tokens/s：`1e9/(3000×3600)=92.6h` 到 `46.3h`；4090：$82–$41；A100：$194–$97。
- 2B，1.5k–3k：185.2–92.6h；4090：$165–$82；A100：$387–$194。
- 4B，700–1.5k：396.8–185.2h；4090：$353–$165；A100：$829–$387。
- 9B，350–800：793.7–347.2h；4090：$706–$309；A100：$1,659–$726。
- 27B，120–300：2,314.8–925.9h；4090：$2,060–$824；A100：$4,838–$1,935。

**与报告表一致**。再次强调：有效吞吐是假设值，必须实测。

### 5.3 API 蒸馏成本复算

DeepSeek 价格（峰值）：V4.1-Flash 输入 $0.30/M、输出 $1.20/M；V4-Pro 输入 $1.32/M、输出 $3.96/M；非峰值半价。

| 场景 | 输入 | 输出 | Flash 峰值 | Flash 非峰 | Pro 峰值 | Pro 非峰 |
|---|---:|---:|---:|---:|---:|---:|
| 10k × (500 in, 2k out) | 5M | 20M | `5×0.3+20×1.2=$25.5` | $12.75 | `5×1.32+20×3.96=$85.8` | $42.9 |
| 50k × (500 in, 2.5k out) | 25M | 125M | `25×0.3+125×1.2=$157.5` | $78.75 | `25×1.32+125×3.96=$528` | $264 |
| 100k × (500 in, 4k out) | 50M | 400M | `50×0.3+400×1.2=$495` | $247.5 | `50×1.32+400×3.96=$1,650` | $825 |

**本地教师**（A100 80GB $2.09/h，生成吞吐为估算）：
- 9B，1,500 tokens/s，125M 输出：`125e6/(1500×3600)=23.15h`；×2.09=$48.4；加 20% 调度/输入开销 ≈ $58。
- 9B，400M：74.07h；×2.09=$154.8；+20% ≈ $186。
- 27B，500 tokens/s，125M：69.44h；×2.09=$145.1；+20% ≈ $174。
- 27B，400M：222.2h；×2.09=$464.4；+20% ≈ $557。
- R1-Distill-32B，400 tokens/s，125M：86.8h；×2.09=$181.4；+20% ≈ $218。

### 5.4 单卡边界表（来自厂商 + 估算）

| 显存 | 结论 | 依据 |
|---|---|---|
| 8GB | 0.8B/2B bf16 LoRA；4B QLoRA（Qwen3.5 不推荐） | Unsloth 3GB/5GB；估算 |
| 12GB | 4B bf16 LoRA（10GB，短序列）；9B QLoRA | Unsloth 10GB；估算 |
| 16GB | 4B LoRA 4k–8k；9B QLoRA；0.8B 全参 | 估算 |
| 24GB | 9B bf16 LoRA（22GB）；9B QLoRA；27B QLoRA 不可靠 | Unsloth 22GB；Axolotl 47GiB |
| 48GB | 9B LoRA 长序列；27B QLoRA（47GiB）；4B 全参可能 | Axolotl；估算 |
| 80GB | 27B bf16 LoRA（56GB）；35B-A3B（74GB）；4B 全参；9B 全参偏紧 | Unsloth；估算 |

---

## 6. 冲突、口径与待核实

| 项 | 说法 A | 说法 B | 处理 |
|---|---|---|---|
| Qwen3.5-4B 参数量 | 模型卡 4B | HF Base 5B params（含视觉塔）；第三方 4.66B | 报告按“4B 级”；显存按 5B 留余量 |
| Qwen3.5 QLoRA | Unsloth 不推荐 | Axolotl 提供 QLoRA 配置（27B 约 47GiB）；ms-swift 未推荐 | 主推 bf16 LoRA；QLoRA 仅作显存兜底并要求对照 |
| QLoRA 27B 显存 | 理论 18–24GB | Axolotl 实际约 47GiB | 报告同时给出；建议 48GB 卡 |
| LLaMA-Factory Qwen3.5 | 主 README 模型表未列 | 仓库有 `qwen3_5` 模板/KTransformers 示例 | 主示例用 Qwen3-4B；Qwen3.5 用 ms-swift/Unsloth/Axolotl |
| 全参显存 | Unsloth “4× LoRA” | 16 bytes/param 公式 | 两者并列；公式更保守，实际需实测 |
| Qwen3.5 上下文扩展 | 模型卡 1,010,000 | 未独立实测 | 只作为声明；长上下文需 RULER/needle 实测 |
| Qwen3.5 音频 | tokenizer 有音频 token | 4B 模型卡 image-text-to-text | 按“4B 不支持音频”处理；音频用 Qwen3-Omni/ASR/TTS |
| R1-0528 tokenizer | 架构同 Qwen3-8B | tokenizer 与 R1-0528 相同 | 必须使用 R1-0528-Qwen3-8B 仓库全套配置 |
| Tulu 3 精确数字 | 论文有精确子集计数 | 本报告未逐一核实 | 只引用 100K–1M 量级；精确数字需查论文附录 |
| 回放比例 | 论文证明 replay 有效 | 未给固定比例 | 报告 5–15% 是工程估算 |
| 合成数据占比 | 无统一论文定值 | 报告 30–50% 建议 | 标注为工程经验；需按任务验证 |
| FineWeb/Dolma 许可 | ODC-By | 已从数据集卡确认 | 已核实 |
| DeepSeek 数据可训练条款 | 开源 R1 权重 MIT 允许蒸馏 | API 输出受服务条款约束 | 需法务核对；报告未给法律结论 |

---

## 7. 本轮未验证/未执行

1. **未实际训练任何模型**：所有显存/吞吐/成本均为公式与厂商数据推算；未在 Qwen3.5-4B/9B、4090/A100 上跑基准。
2. **未实测 Qwen3.5 的 QLoRA vs bf16 LoRA**：报告只给出冲突与验证建议，未给出自己的对比结论。
3. **未实测长上下文 262K/1M**：未做 RULER/needle。
4. **未实测 Qwen3.5 视觉/视频训练**：未跑多模态 SFT；只引用官方/框架说明。
5. **未实测 GRPO/GKD 的领域提升**：ms-swift/NeMo 数字为厂商自报；报告未复现。
6. **未核对 Qwen API 价格**：抓取失败；报告未使用 Qwen API 作为教师成本。
7. **未核对 LLaMA-Factory 当前版本对 Qwen3.5 的正式支持**：只确认仓库有模板/示例，未安装运行。
8. **未核对 Qwen3.5 博客正文**：只取到标题；模型细节用模型卡/配置。
9. **未逐条核对 Tulu 3 论文所有子集计数**：只引用 HF 卡片量级。
10. **未做法律意见**：数据许可、PII、API 条款需法务/安全团队确认。

---

## 8. 复算脚本（Python）

```python
# 复算报告第 5 节的显存/成本表；仅用于核对算术，不代表实测
import math

PRICE = {  # RunPod 2026-12-15, Secure Cloud, USD/GPU-hour
    "4090": 0.89, "A100_80": 2.09, "A100_SXM": 2.19,
    "H100_PCIe": 2.89, "H100_SXM": 4.39, "L40S": 1.09, "A6000": 0.69,
}

def full_ft_gb(params_b, bytes_per_param=16, act_gb=0):
    return params_b * bytes_per_param + act_gb

def lora_gb(base_params_b, adapter_params_m=0, act_gb=0):
    return base_params_b * 2 + adapter_params_m / 1000 * 16 + act_gb

def hours_for_tokens(tokens, tok_s_per_gpu, gpus=1):
    return tokens / (tok_s_per_gpu * 3600 * gpus)

def cost(tokens, tok_s_per_gpu, price_per_gpu_h, gpus=1, overhead=1.0):
    return hours_for_tokens(tokens, tok_s_per_gpu, gpus) * price_per_gpu_h * gpus * overhead

print("全参估算 (GB):")
for name, p, act in [("0.8B", 0.8, 2), ("2B", 2, 3), ("4B", 4, 4),
                     ("9B", 9, 6), ("27B", 27, 10)]:
    print(name, round(full_ft_gb(p, 16, act), 1))

print("\n1B tokens 单卡小时/成本:")
for name, lo, hi in [("0.8B", 3000, 6000), ("2B", 1500, 3000),
                     ("4B", 700, 1500), ("9B", 350, 800), ("27B", 120, 300)]:
    print(name,
          "h:", round(hours_for_tokens(1e9, lo), 1), "-", round(hours_for_tokens(1e9, hi), 1),
          "4090 $:", round(hours_for_tokens(1e9, lo) * PRICE["4090"], 1),
          "-", round(hours_for_tokens(1e9, hi) * PRICE["4090"], 1),
          "A100 $:", round(hours_for_tokens(1e9, lo) * PRICE["A100_80"], 1),
          "-", round(hours_for_tokens(1e9, hi) * PRICE["A100_80"], 1))

# DeepSeek API 复算
def ds_cost(in_m, out_m, in_price, out_price):
    return in_m * in_price + out_m * out_price

for name, i, o in [("10k×2k", 5, 20), ("50k×2.5k", 25, 125), ("100k×4k", 50, 400)]:
    print(name, "Flash:", round(ds_cost(i, o, 0.30, 1.20), 1),
          "Pro:", round(ds_cost(i, o, 1.32, 3.96), 1),
          "off-peak Flash:", round(ds_cost(i, o, 0.15, 0.60), 1))
```

> 运行结果应与报告第 5 节的表一致；若有差异，以脚本为准，并更新报告。

---

## 9. 结论

- 报告中的**模型/框架/价格**关键事实已用一级来源核对，置信度高。
- **显存/吞吐/成本**是估算，置信度低-中；报告已明确标注，并给出公式与复算脚本。
- 最大不确定项：Qwen3.5 的 QLoRA 质量、LLaMA-Factory 对 Qwen3.5 的正式支持、长上下文/音频能力、以及所有未实测的 GPU 吞吐。
- 建议下一步（若有算力）：在 1×4090 上跑 Qwen3.5-4B bf16 LoRA 100 步基准，在 1×A100 上跑 9B QLoRA/LoRA 对照，用同一 1k 条数据比较吞吐与领域评测，以替换本报告的估算区间。
