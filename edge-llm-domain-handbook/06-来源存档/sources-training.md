# 来源存档 · 领域化训练、蒸馏与数据工程

> 专题：02-领域训练与蒸馏 ｜ 存档日期：2026-12-29 ｜ 所有链接访问日期：**2026-12-29**
> 用途：为 `01-调研资料/02-领域训练与蒸馏.md` 与 `05-验证与记录/facts-training.md` 提供可追溯来源。
> 级别：**一级**＝官方模型卡/官方文档/官方仓库/论文原文/官方价格页；**一级（元数据）**＝Hugging Face 元数据/配置文件；**二级**＝媒体/聚合/第三方教程（仅作背景，关键数字已尽量用一级来源交叉验证）。

## 1. 模型与官方发布

| # | 来源 | 链接 | 级别 | 本文用它支持什么 | 抓取状态 |
|---|---|---|---|---|---|
| M1 | Qwen3.5-4B 模型卡 | https://huggingface.co/Qwen/Qwen3.5-4B | 一级 | 4B 架构、262,144 上下文、可扩展至 1,010,000、Apache-2.0、基准、混合思考、视觉编码器 | 已抓取（页面截断，关键段落已读） |
| M2 | Qwen3.5-4B-Base 模型卡 | https://huggingface.co/Qwen/Qwen3.5-4B-Base | 一级 | Base 用于微调；控制 token 已训练；官方 chat template 可做高效 LoRA、无需微调 embedding；模型体积 5B params（HF 显示） | 已抓取 |
| M3 | Qwen3.5-4B config.json | https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/config.json | 一级（元数据） | 32 层、hidden 2560、MLP 9216、词表 248320、3:1 GDN/全注意力、视觉塔 24 层、max_position_embeddings 262144、mRoPE | 已抓取原文 |
| M4 | Qwen3.5-4B tokenizer_config.json | https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/tokenizer_config.json | 一级（元数据） | chat template、reasoning_content/content、enable_thinking、图像/视频/音频特殊 token、system 不能含图像 | 已抓取原文 |
| M5 | Qwen3.5-9B config.json | https://huggingface.co/Qwen/Qwen3.5-9B/raw/main/config.json | 一级（元数据） | 9B：32 层、hidden 4096、上下文 262144 | 已抓取原文 |
| M6 | Qwen3.5-0.8B config.json | https://huggingface.co/Qwen/Qwen3.5-0.8B/raw/main/config.json | 一级（元数据） | 0.8B：24 层、hidden 1024、上下文 262144 | 已抓取原文 |
| M7 | Qwen3.5-27B config.json | https://huggingface.co/Qwen/Qwen3.5-27B/raw/main/config.json | 一级（元数据） | 27B：64 层、hidden 5120、上下文 262144 | 已抓取原文 |
| M8 | Qwen3.5-35B-A3B config.json | https://huggingface.co/Qwen/Qwen3.5-35B-A3B/raw/main/config.json | 一级（元数据） | 35B-A3B：40 层、256 专家、每 token 取 8、hidden 2048、router_aux_loss_coef 0.001、上下文 262144 | 已抓取原文 |
| M9 | Qwen3.5-0.8B 模型卡 | https://huggingface.co/Qwen/Qwen3.5-0.8B | 一级 | 端侧 0.8B 存在、Apache-2.0、image-text-to-text | 元数据/页面 |
| M10 | Qwen3.5-2B 模型卡 | https://huggingface.co/Qwen/Qwen3.5-2B | 一级 | 2B 存在、Apache-2.0 | 元数据/页面 |
| M11 | Qwen3.5-9B 模型卡 | https://huggingface.co/Qwen/Qwen3.5-9B | 一级 | 9B 存在、Apache-2.0、MMLU-Pro 82.5 等 | 元数据/页面 |
| M12 | Qwen3.5-27B 模型卡 | https://huggingface.co/Qwen/Qwen3.5-27B | 一级 | 27B 存在、Apache-2.0 | 元数据/页面 |
| M13 | Qwen3.5-35B-A3B 模型卡 | https://huggingface.co/Qwen/Qwen3.5-35B-A3B | 一级 | MoE 35B-A3B 存在 | 元数据/页面 |
| M14 | Qwen3.5 官方博客 | https://qwen.ai/blog?id=qwen3.5 | 一级 | 官方发布说明；标题“Qwen3.5：迈向原生多模态智能体”；模型卡引用为技术细节入口 | **仅取到标题**（正文为动态页，未完整抓取） |
| M15 | Qwen3.5 模型合集 | https://huggingface.co/collections/Qwen/qwen35 | 一级 | 家族模型列表 | 页面 |
| M16 | Qwen3-4B-Instruct-2507 模型卡 | https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507 | 一级 | LLaMA-Factory 示例使用的回退底座 | 页面/元数据 |
| M17 | DeepSeek-R1 蒸馏模型卡（以 Distill-Qwen-7B 为例） | https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B | 一级 | R1-Zero/R1 方法、6 个蒸馏尺寸、约 800k R1 样本微调 Qwen 系列、MIT、使用建议 | 已抓取 |
| M18 | DeepSeek-R1-0528-Qwen3-8B 模型卡 | https://huggingface.co/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B | 一级 | R1-0528 升级、AIME 2025 70→87.5、平均 12K→23K token、蒸到 Qwen3-8B Base、tokenizer 需用其仓库 | 已抓取 |
| M19 | DeepSeek API 定价 | https://api-docs.deepseek.com/quick_start/pricing | 一级 | V4.1-Flash/V4-Pro 输入/输出/缓存价格、峰值/非峰值、1M 上下文、384K 输出、视觉支持差异 | 已抓取 |
| M20 | 千问AI平台·模型微调概览 | https://platform.qianwenai.com/docs/developer-guides/fine-tuning/overview | 一级 | CPT/SFT/DPO 定位、CPT→SFT→DPO 顺序、CPT 10M tokens/SFT 1,000 条/DPO 100 组、LoRA/全参、CPT 仅全参 | 已抓取 |
| M21 | HF 元数据快照（本地） | `06-来源存档/hf_metadata_2026-12-29.json` | 一级（元数据） | Qwen3.5 各尺寸 createdAt、license、DeepSeek R1 系列 ID | 本地文件已查询 |
| M22 | Qwen3.5 官方组织与仓库入口 | https://github.com/QwenLM/Qwen3.5 | 一级 | Qwen3.5 仓库（抓取时重定向到 Qwen3.8 仓库，说明 2026-12 主线已到 3.8） | 重定向，状态需注意 |

## 2. 训练框架与工具

| # | 来源 | 链接 | 级别 | 本文用它支持什么 | 抓取状态 |
|---|---|---|---|---|---|
| F1 | LLaMA-Factory README | https://github.com/hiyouga/LLaMA-Factory | 一级 | 支持 100+ 模型；SFT/CPT/DPO/KTO/ORPO/SimPO/PPO/RM；QLoRA 2–8bit；模型表（未列 Qwen3.5） | 已抓取 README |
| F2 | LLaMA-Factory examples README | https://github.com/hiyouga/LLaMA-Factory/blob/main/examples/README.md | 一级 | QLoRA/DPO/合并命令；合并时不要用量化模型 | 已抓取 |
| F3 | LLaMA-Factory Qwen3 LoRA SFT YAML | https://github.com/hiyouga/LLaMA-Factory/blob/main/examples/train_lora/qwen3_lora_sft.yaml | 一级 | 示例字段（model/method/dataset/train） | 已抓取 raw |
| F4 | LLaMA-Factory Qwen3 QLoRA YAML | https://github.com/hiyouga/LLaMA-Factory/blob/main/examples/train_qlora/qwen3_lora_sft_otfq.yaml | 一级 | 4-bit bnb、rank 8、target all、lr 1e-4、3 epoch、bs 1/ga 8、cutoff 2048 | 已抓取 raw |
| F5 | LLaMA-Factory Qwen3 DPO YAML | https://github.com/hiyouga/LLaMA-Factory/blob/main/examples/train_lora/qwen3_lora_dpo.yaml | 一级 | `pref_beta: 0.1`、`pref_loss: sigmoid`、DPO lr 5e-6 | 已抓取 raw |
| F6 | ms-swift Qwen3.5 最佳实践 | https://swift.readthedocs.io/en/v4.1/BestPractices/Qwen3_5-Best-Practice.html | 一级 | Qwen3.5-4B LoRA（4×20GiB、12 分钟演示）、依赖、GDN packing 限制、GRPO/GKD 结果与命令 | 已抓取全文 |
| F7 | Unsloth Qwen3.5 微调指南 | https://unsloth.ai/docs/models/qwen3.5/fine-tune | 一级 | bf16 LoRA 显存表、QLoRA 不推荐、1.5×/50% 自报、推理样本 ≥75%、FFT 约 4× LoRA | 已抓取（GitBook 页面，含 .md 版本） |
| F8 | Axolotl Qwen3.5 指南 | https://docs.axolotl.ai/docs/models/qwen3.5.html | 一级 | 全系 early-fusion VLM；GDN LoRA target；FLA 用于 packing；27B QLoRA ~47GiB、27B FFT ~53GiB、9B FFT ~61GiB；多模态配置 | 已抓取 |
| F9 | Axolotl Quickstart | https://docs.axolotl.ai/docs/getting-started.html | 一级 | YAML 驱动、`axolotl train`/`merge-lora` | 已抓取 |
| F10 | TRL 文档首页 | https://huggingface.co/docs/trl/main/en/index | 一级 | 版本 v1.20.0；SFT/DPO/GRPO/GKD/KTO 等 | 已抓取 |
| F11 | TRL DPO | https://huggingface.co/docs/trl/main/en/dpo_trainer | 一级 | DPO 格式、loss_type、PEFT、VLM `max_length=None`、LoRA lr 约 1e-5 | 已抓取 |
| F12 | TRL GRPO | https://huggingface.co/docs/trl/main/en/grpo_trainer | 一级 | GRPO 公式、0.5B 8GPU 约 1 天、beta 默认 0、scale_rewards 选项 | 已抓取 |
| F13 | TRL GKD | https://huggingface.co/docs/trl/main/en/gkd_trainer | 一级 | lmbda/seq_kd/beta 含义；`trl.experimental.gkd`；Qwen2 示例 | 已抓取 |
| F14 | TRL LoRA Without Regret | https://huggingface.co/docs/trl/main/en/lora_without_regret | 一级 | 全线性层、SFT rank 256/RL 1–32、lr 10×、batch<32、约 67% 算力 | 已抓取 |
| F15 | PEFT LoRA 文档 | https://huggingface.co/docs/peft/main/en/developer_guides/lora | 一级 | LoRA 初始化、target_modules="all-linear"、QLoRA 风格、合并 | 已抓取 |
| F16 | PEFT 模型合并文档 | https://huggingface.co/docs/peft/main/en/developer_guides/model_merging | 一级 | `merge_and_unload` 等 | 页面（未逐段抓取） |
| F17 | DeepSpeed 训练文档 | https://www.deepspeed.ai/training/ | 一级 | ZeRO-1/2/3、offload、8× 内存降低、单卡 13B 等（官方历史口径） | 已抓取 |
| F18 | Megatron-LM README | https://github.com/NVIDIA/Megatron-LM | 一级 | TP/PP/DP/EP/CP、FP16/BF16/FP8/FP4、Megatron Core 0.19、Megatron Bridge | 已抓取 |
| F19 | torchtune README | https://github.com/pytorch/torchtune | 一级 | “no longer actively maintained”；recipes；Qwen3 支持 | 已抓取 |
| F20 | verl README | https://github.com/verl-project/verl | 一级 | RL 框架；FSDP2/Megatron；vLLM/SGLang；Qwen3.5；GRPO/PPO/DAPO/GSPO | 已抓取 |
| F21 | OpenRLHF README | https://github.com/OpenRLHF/OpenRLHF | 一级 | Ray+vLLM+DeepSpeed；PPO/GRPO/REINFORCE++/RLOO；Qwen3.5 VLM RLHF；生成占 80% 时间 | 已抓取 |
| F22 | NVIDIA NeMo RL Qwen3.5 | https://docs.nvidia.com/nemo/rl/guides/models/qwen/qwen3-5 | 一级 | 9B 1n8g、35B-A3B 2n8g、397B 32n8g；max_new_tokens≥8192；冻结视觉；router aux loss；FLA | 已抓取 |
| F23 | Hugging Face TRL/Unsloth 版本说明 | https://huggingface.co/docs/trl/main/en/installation | 一级 | 版本/安装（main 需源码安装） | 页面 |
| F24 | mergekit | https://github.com/arcee-ai/mergekit | 一级 | TIES/DARE/SLERP 实现 | 仓库 |

## 3. 论文与方法（arXiv 摘要页）

| # | 来源 | 链接 | 本文用它支持什么 |
|---|---|---|---|
| P1 | LoRA | https://arxiv.org/abs/2106.09685 | 冻结权重+低秩分解；可训练参数减少 10,000×、显存减少约 3×；无额外推理时延 |
| P2 | QLoRA | https://arxiv.org/abs/2305.14314 | 4-bit NF4、双量化、分页优化器；65B 单卡 48GB 微调 |
| P3 | LIMA | https://arxiv.org/abs/2305.11206 | 约 1,000 条高质量样本、无 RLHF 的对齐效果；“Less is More” |
| P4 | Self-Instruct | https://arxiv.org/abs/2212.10560 | 175 条种子、约 52k 指令、过滤流程 |
| P5 | WizardLM / Evol-Instruct | https://arxiv.org/abs/2304.12244 | 指令演化（深度/广度） |
| P6 | DeepSeek-R1 | https://arxiv.org/abs/2501.12948 | R1-Zero/R1、纯 RL 激发推理、蒸馏小模型 |
| P7 | GKD | https://arxiv.org/abs/2306.13649 | on-policy 蒸馏、JSD beta、lmbda/seq_kd |
| P8 | DPO | https://arxiv.org/abs/2305.18290 | 直接偏好优化、beta、无需奖励模型 |
| P9 | DeepSeekMath / GRPO | https://arxiv.org/abs/2402.03300 | GRPO 提出、数学预训练 |
| P10 | Tulu 3 | https://arxiv.org/abs/2411.15124 | SFT→DPO→RLVR、on-policy 偏好、去污染、开发/未见评测 |
| P11 | KTO | https://arxiv.org/abs/2402.01306 | 非成对偏好 |
| P12 | ORPO | https://arxiv.org/abs/2403.07691 | 单阶段 SFT+偏好、无参考模型 |
| P13 | SimPO | https://arxiv.org/abs/2405.14734 | 参考无关、长度归一化 |
| P14 | DAPO | https://arxiv.org/abs/2503.14476 | 大规模 RL 工程改进 |
| P15 | LoRA Learns Less and Forgets Less | https://arxiv.org/abs/2405.09673 | 代码/数学 CPT 20B tokens：LoRA 弱于全参但更少遗忘 |
| P16 | Simple and Scalable Strategies to Continually Pre-train LLMs | https://arxiv.org/abs/2403.08763 | LR re-warming/re-decay + replay 可追平重训；405M/10B |
| P17 | TIES | https://arxiv.org/abs/2306.01708 | 模型合并 |
| P18 | DARE | https://arxiv.org/abs/2311.03099 | 模型合并 |
| P19 | MT-Bench / LLM-as-a-Judge | https://arxiv.org/abs/2306.05685 | LLM judge 与人类一致性、偏差 |
| P20 | Is LLM-as-a-Judge Robust? | https://arxiv.org/abs/2402.14016 | 对抗短语抬高绝对分；成对比较更稳 |
| P21 | STaR | https://arxiv.org/abs/2203.14465 | 生成-筛选-再训练 |
| P22 | ReST | https://arxiv.org/abs/2308.08998 | 拒绝采样/自训练 |
| P23 | RAFT | https://arxiv.org/abs/2403.10131 | 领域 RAG 微调 |
| P24 | YaRN | https://arxiv.org/abs/2309.00071 | 上下文扩展 |
| P25 | Datasheets for Datasets | https://arxiv.org/abs/1803.09010 | 数据卡 |
| P26 | AlpaGasus | https://arxiv.org/abs/2307.08701 | 52k→9k 精选 |
| P27 | Textbooks Are All You Need | https://arxiv.org/abs/2306.11644 | 合成/精选数据质量 |
| P28 | Deduplicating Training Data Makes Language Models Better | https://arxiv.org/abs/2107.06499 | MinHash 去重、减少记忆、改善泛化 |
| P29 | The FineWeb Datasets | https://arxiv.org/abs/2406.17557 | 网页语料清洗/去重/质量过滤 |
| P30 | Dolma | https://arxiv.org/abs/2402.00159 | 3T tokens 开放语料 |
| P31 | Gopher | https://arxiv.org/abs/2112.11446 | 质量过滤规则、语言模型 scaling |

## 4. 数据、工具与评测资源

| # | 来源 | 链接 | 级别 | 本文用它支持什么 |
|---|---|---|---|---|
| D1 | FineWeb 数据集卡 | https://huggingface.co/datasets/HuggingFaceFW/fineweb | 一级 | 数据集许可（ODC-By）、规模、去重/过滤 |
| D2 | Dolma 数据集卡 | https://huggingface.co/datasets/allenai/dolma | 一级 | 3T tokens、许可（以卡片为准） |
| D3 | Tulu 3 SFT mixture | https://huggingface.co/datasets/allenai/tulu-3-sft-mixture | 一级 | SFT 数据规模 100K–1M、ODC-BY |
| D4 | UltraFeedback | https://huggingface.co/datasets/openbmb/UltraFeedback | 一级 | 偏好数据示例 |
| D5 | RLVR 数据（Tulu 3） | https://huggingface.co/datasets/allenai/RLVR-GSM-MATH-IF-Mixed-Constraints | 一级 | 可验证奖励数据 |
| D6 | Microsoft Presidio | https://microsoft.github.io/presidio/ | 一级 | PII 检测/匿名化 |
| D7 | datasketch | https://github.com/ekzhu/datasketch | 一级 | MinHash/LSH |
| D8 | text-dedup | https://github.com/ChenghaoMou/text-dedup | 一级 | MinHash/SimHash 去重 |
| D9 | OLMES | https://github.com/allenai/olmes | 一级 | Tulu 3 评测工具 |
| D10 | open-instruct 去污染 | https://github.com/allenai/open-instruct/tree/main/decontamination | 一级 | 去污染实现参考 |

## 5. 硬件与价格

| # | 来源 | 链接 | 级别 | 本文用它支持什么 |
|---|---|---|---|---|
| H1 | RunPod GPU 定价 | https://www.runpod.io/pricing | 一级 | 2026-12-15 更新：4090 $0.89/h、A100 PCIe $2.09/h、A100 SXM $2.19/h、H100 PCIe $2.89/h、H100 SXM $4.39/h、L40S $1.09/h、A6000 $0.69/h；存储 $0.10/GB/mo |
| H2 | DeepSeek API 定价 | https://api-docs.deepseek.com/quick_start/pricing | 一级 | 蒸馏成本核算 |

## 6. 未取到全文 / 仅元数据 / 需复核的链接

| 链接 | 问题 | 处理 |
|---|---|---|
| https://qwen.ai/blog?id=qwen3.5 | 动态页，web_fetch 只返回标题 | 只用模型卡与 config 的一级信息；博客具体表述未引用 |
| https://platform.qianwenai.com/docs/developer-guides/getting-started/model-prices | 抓取时连接中断 | 本报告未使用 Qwen API 价格；需要时重查 |
| https://github.com/hiyouga/LLaMA-Factory/blob/main/examples/train_qlora/README.md | 404（路径不存在） | 改用 examples/README.md 与 `qwen3_lora_sft_otfq.yaml` |
| https://github.com/hiyouga/LLaMA-Factory/blob/main/examples/train_qlora/qwen3_lora_sft_bnb_nf4.yaml | 404 | 不存在；官方 QLoRA 示例是 `qwen3_lora_sft_otfq.yaml` |
| https://github.com/QwenLM/Qwen3.5 | 抓取时重定向到 Qwen3.8 仓库 | 仅作入口；Qwen3.5 细节用模型卡/配置 |
| https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/tokenizer_config.json | 内容为转义 JSON，需小心解析 | 只用结构/字段结论；未逐字符复刻模板 |
| https://arxiv.org/abs/2402.14016 | 最初误以为是“持续预训练”论文，实际是“LLM-as-a-Judge 鲁棒性” | 已更正为 P20；持续预训练用 2403.08763 |

## 7. 检索记录（2026-12-29）

- 引擎：Bing、Exa、Keenable、Firecrawl、Parallel、You 等（部分请求 429/超时，已换引擎）。
- 关键词：
  - `Qwen3.5 0.8B 2B 4B 9B release`、`Qwen3.5 technical report`、`Qwen3.5 fine-tuning documentation`；
  - `DeepSeek-R1-Distill-Qwen-7B huggingface`、`DeepSeek API pricing`；
  - `LLaMA-Factory QLoRA Qwen3`、`Unsloth Qwen3.5`、`Axolotl Qwen3.5`、`ms-swift Qwen3.5`、`TRL GKD`；
  - `Tulu 3 post-training`、`LoRA Learns Less and Forgets Less`、`continual pre-training replay`、`RunPod pricing`。

## 8. 引用与许可注意事项

- Qwen3.5 系列为 Apache-2.0；DeepSeek-R1 系列为 MIT；R1-Distill-Llama 继承 Llama 许可。再发布派生模型时请保留上游许可证/NOTICE。
- FineWeb、Dolma、Tulu 3 数据为 ODC-By/ODC-BY（以数据集卡为准）；Common Crawl 需核对 ToS；GitHub 代码逐仓库核对许可证。
- 论文只引用公开摘要/结论；未复制受版权保护的正文。
- 所有价格、显存、吞吐均为特定日期/环境的值；请在采购/训练前重查。
