# sources-hardware.md — 硬件、成本与性能基准来源存档

> 对应报告：`01-调研资料/10-硬件与成本.md`
> 访问日期：2026-12-29（除特别注明外）
> 价格快照窗口：2026-12-11 至 2026-12-28
> 说明：本文件记录每个来源的标题、发布者、URL、日期、取用方式（全文抓取/搜索摘要/二手引用）与关键数据，便于复核。搜索摘要类来源在正文中已尽量交叉验证；关键价格/规格优先采用官方或可复核的第三方跟踪页。
>
> **主笔校正（2026-12-29）**：S27/S28 的 API 价格来自第三方聚合站 CostPerPrompt，与官方定价页不一致。经复核 DeepSeek 官方定价页（https://api-docs.deepseek.com/quick_start/pricing/ ），V4.1-Flash 为峰值 $0.30 输入 / $1.20 输出每百万 token，非峰值减半（$0.15/$0.60），缓存命中输入峰值 $0.006 / 非峰值 $0.003；正文 2.6、4.5、4.6 及 TL;DR 已按官方价重算。Qwen3.5-35B-A3B 等 Qwen 价格仍为第三方报价，仅作量级参考；采购/预算前请以官方页面为准。

## 1. 来源分级

| 级别 | 定义 | 本文示例 |
|---|---|---|
| A 官方 | 厂商官网/官方文档/官方 GitHub/官方基准 | NVIDIA Jetson FAQ、RKLLM benchmark、Raspberry Pi 产品页、Hailo Model Zoo |
| B 第三方实测 | 有测试方法、条件、可复现数据的独立评测/社区基准 | Hive Benchmarks、BAEM1N、L'Atlas、LLM Research、Rubén Salas |
| C 聚合/跟踪 | 价格跟踪、榜单、汇总，注明采样方法与日期 | The Local Bench、Tom's/UltraGamerZ、EverXCloud、Metarix、CostPerPrompt |
| D 估算/待核实 | 本文按公式推算，或检索不到可靠来源 | RK1820、RB3 Gen 2 价格、RTX 4070 Ti Super 价格 |

## 2. 来源清单

| 编号 | 标题 | 发布者 | URL | 发布/更新日期 | 取用方式 | 关键数据 | 级别/备注 |
|---|---|---|---|---|---|---|---|
| S01 | GPU Price Tracker: Street Price vs MSRP | UltraGamerZ（引用 Tom's Hardware GPU price index） | https://www.ultragamerz.com/data/gpu-prices/ | 2026-12-23/24 | 全文抓取 | 13 款卡全部高于 MSRP：5090 $6,999（+250%）、5080 $1,999（+100%）、5070 Ti $1,399（+87%）、5060 Ti 16GB $829（+93%）、RX 9070 XT $999（+67%）、Arc B580 $729（+193%）；历史价表 | C；与 thelocalbench 的 B580 $500、5080 $1,900 有差异，已在正文标注区间 |
| S02 | AI hardware prices: what it costs today（价格 API + 榜单） | The Local Bench | https://thelocalbench.com/hardware/prices；https://thelocalbench.com/api/v1/hardware.json；https://thelocalbench.com/hardware/type/gpu；/type/desktop | 2026-12-25 | 全文抓取 + JSON 解析 | 3060 12GB 二手 $325、3090 24GB 二手 $1,324、4060 Ti 16GB $959、4090 $4,799、5060 Ti 16GB $829、5070 Ti $1,450、5080 $1,900、5090 $7,000、7900 XTX $1,544、9070 XT $1,045、Arc B580 $500、B50 $600、B60 $1,000、B70 $1,820、RTX PRO 5000 $8,200、RTX PRO 6000 $16,000、Mac mini M4 16GB $649、M5 Max 128GB $5,399、M5 Ultra 96GB $5,499、DGX Spark $6,950、GMKtec EVO-X2 64GB $2,200/128GB $3,650、Framework 128GB $3,449/192GB $6,799；Qwen3 8B 估算 tok/s | C；价格不含税/运费；Qwen3 8B 为估算（标注）；硬件带宽/功耗字段为 sourced/estimate 混合 |
| S03 | NVIDIA Jetson Lineup 2026: Every Module and Developer Kit Price, Memory and TOPS | Physical AI Lab | https://physicalailab.io/en/nvidia-jetson-lineup-price-memory-tops-2026/ | 2026-11-08/12-15 | 全文抓取 | Orin Nano Super 套件 $399、Orin Nano 4GB $349、8GB $399、Orin NX 8GB $649、16GB $999、AGX Orin 32GB $1,799、64GB $2,999、Industrial $3,199、AGX Orin 套件 $3,499、T4000 $2,999、T5000 $4,999、Thor 套件 $5,499；2026-07 涨价（最高 +101%）；旧价 $249/$1,999/$3,499；Orin Nano 2（2027H1，78 TOPS，8GB）；T3000/T2000（2027Q1） | B/C；引用 NVIDIA FAQ 与 CNX Software；价格为 1KU+ 或套件价 |
| S04 | Jetson T5000 vs T4000: Price ($4,999 vs $2,999), Specs | Physical AI Lab | https://physicalailab.io/en/jetson-t5000-vs-t4000-price-specs/ | 2026-11-05/12-08 | 全文抓取 | T5000 128GB/2070 FP4 TFLOPS/273 GB/s/40–130W；T4000 64GB/1200 TFLOPS/273 GB/s/40–70W；Thor 套件 $5,499；涨价前 $2,999/$1,999；无 T4000 套件 | B；引用 NVIDIA FAQ/Thor 页面 |
| S05 | Apple Raises Prices on 14 Products / Apple Hikes M4 Pro Mac Mini Starting Price | MacRumors | https://www.macrumors.com/2026/06/29/apple-raised-prices-on-14-products；https://www.macrumors.com/2026/06/25/apple-hikes-m4-pro-mac-mini-starting-price | 2026-06-25/29 | 搜索摘要 | Mac mini M4 从 $599 涨到 $799；M4 Pro 起价 +$200 到 $1,599 | C；未抓全文，数字来自摘要，建议复核 Apple 官方价 |
| S06 | Used GPU Prices December 2026: What 12GB, 16GB and 24GB Cards Actually Sell For | dev.to / canirunlocal（引用 eBay sold 数据） | https://dev.to/canirunlocal/used-gpu-prices-december-2026-what-12gb-16gb-and-24gb-cards-actually-sell-for-14a | 2026-12-26 | 搜索摘要 | RTX 3060 12GB 中位 $357、Arc B580 二手 $402、RX 9060 XT 16GB $650、RTX 4060 Ti 16GB $680 | C；与 thelocalbench 的 $325/$959 有差异（采样/时间不同），正文采用 thelocalbench 为主、标注二手区间 |
| S07 | The Local Bench 硬件 JSON（Mac mini M4、Mac Studio、DGX Spark 等） | The Local Bench | https://thelocalbench.com/api/v1/hardware.json | 2026-12-25 | 全文抓取（截断，但关键记录已读） | Mac mini M4 16GB：120 GB/s、155W 最大持续、$649；M4 Pro 48GB：273 GB/s、$1,999；M5 Max 128GB：614 GB/s、$5,399、480W；M5 Ultra 512GB：1200 GB/s、$22,299；DGX Spark：273 GB/s、$6,950、140W | C；Apple 不公布芯片 TDP，155W/480W 为整机最大持续功耗 |
| S08 | Small model benchmarks: Mac mini M4 24 GB / Mac Mini Local LLM: What 16 GB Actually Runs / Qwen3.5 9B on M4 | L'Atlas / Petronella Tech / oMLX / llamaperf（经搜索摘要） | https://latlas.dev/en/benchmarks/mac-mini-m4-24gb；https://petronellatech.com/ai/llm-benchmarks/hardware/mac-mini；https://omlx.ai/benchmarks/performance/b2r16b03；https://llamaperf.com/report/3791e06b-a94e-469c-8e4e-2a9897cb01ad | 2026-11/12 | 全文抓取（L'Atlas）；其余为搜索摘要 | L'Atlas：Qwen3.5 9B 24.7 tok/s、4B 29.4、Gemma 4 E4B 45.3（Ollama，512 prompt，16K ctx）；Petronella：M4 16GB Qwen3.5 9B 18 tok/s；oMLX：M4 10c/24GB 20.6 TG、4K PP 223.2；llamaperf：17.42 tok/s | B；不同引擎/量化/上下文，数值不完全可比 |
| S09 | Mini PC Prices: N150, 8845HS and AI Max+ 395 Now | ComputingForGeeks | https://computingforgeeks.com/mini-pc-prices | 2026-11-06 | 搜索摘要 | N150 16GB/500GB 中位 $349；8845HS 32GB 中位 $935；128GB AI Max+ 395 中位 $3,899.99；N150 区间 $280.79–$549.99 | C；Amazon 美国在售挂牌，未税；与 minipc.sh 的 $399/$260 中位有差异，正文采用 CFG 中位并给区间 |
| S10 | Why the Raspberry Pi 5 now costs three times its launch price / Raspberry Pi 5 16GB Price Jumps to $385 | Engadget / Linuxiac | https://engadget.com/2332116/raspberry-pi-5-price-increase；https://linuxiac.com/raspberry-pi-5-16gb-price-jumps-to-385-amid-memory-shortages | 2026-11-02/12-05 | 搜索摘要 | Pi 5 16GB 从 $120（2025-01）涨到 $385（2026-11，第三次涨价，+$80）；内存一年涨 7 倍 | C；建议复核 Raspberry Pi 官网价格 |
| S11 | Orange Pi 5 Plus（16GB） | Maglev Parts（引用 orangepi.net 经销商） | https://trymaglev.com/parts/p/cm-orangepi-5-plus | 2026-12-20 | 搜索摘要 | Orange Pi 5 Plus 16GB 经销商 $390；发布价 $129（低配） | C；制造商页 2026-10-29 拒绝连接；价格以经销商为准 |
| S12 | GPU Rental Price Report, December 2026 | EverXCloud | https://everxcloud.ai/en/reports/gpu-rental-price-report-2026-12 | 2026-12-11（部分复读到 12-28） | 全文抓取 | 16 家云、10 种 GPU、111 个价格；H100 SXM 按需中位 $4.35（$3.20–$8.07）、抢占中位 $2.27；H200 $5.00；B200 $8.99；B300 $10.75；A100 $1.49；L40S $1.52；4090 $0.64；5090 $1.02；RTX PRO 6000 $2.19 | C；官方公开价，未税；不含 Vast.ai 等市场型平台 |
| S13 | NVIDIA RTX 4090 Pricing | Beam | https://www.beam.cloud/blog/nvidia-rtx-4090-pricing | 2026-12-26 | 全文抓取 | 4090 按需 $0.17–$0.89/h、16 家中位 $0.51；5090 中位 $0.72；A6000 48GB 起 $0.56 | C；与 EverXCloud 的 4090 中位 $0.64 有差异（样本不同），正文给区间 |
| S14 | Cloud GPU Pricing: H100, H200, B200 and B300 Per Hour Compared | Metarix | https://metarix.io/cloud-gpu-pricing | 2026-12-18/25 | 全文抓取 | H100 最低 $4.39（Runpod）、AWS $6.88、CoreWeave $8.07；B200 最低 $7.69（Lambda）；L40S $1.09；A100 $2.19；H200 $5.29；B300 $9.29；Modal H100 $3.95/B200 $6.25；H100 新卡约 $31k、8×HGX $250k–$320k；买 vs 租 8,115h（$4.39）/16 个月（$3.08） | C；引用 Silicon Data/CloudZero |
| S15 | Jetson Orin Nano vs Orin NX: Price, Specs + Which to Buy Picker | Physical AI Lab | https://physicalailab.io/en/jetson-orin-nano-vs-nx-robot-development/ | 2026-10-14/12-21 | 全文抓取 | Orin Nano Super 套件 $399、8GB、67 TOPS、7–25W、102 GB/s；Orin NX 8GB $649/117 TOPS；16GB $999/157 TOPS；Super 模式 GPU 1020MHz/CPU 1.7GHz；JetPack 7.2.1 | B；引用 NVIDIA 官方规格与 FAQ |
| S16 | Raspberry Pi AI HAT+ 2: Specs, Models, Setup and Real LLM Speeds | Local AI Scout | https://localaiscout.com/raspberry-pi-ai-hat-2/ | 2026-10-29/12-28 | 全文抓取 | AI HAT+ 2 $200（首发 $130，2026-04 +$50）；Hailo-10H 40 TOPS INT4/20 INT8、8GB、2.5W、A8W4、2048 上下文；Hailo 模型速度表（Qwen2 1.5B 8.06、Qwen3 4B 2.07、Gemma 4 E2B 5.47 等）；Geerling 对比（Pi 5 CPU 12.47 vs HAT 8.25 等）；整机峰值 7.1W vs 12.3W；构建成本约 $440–$480 | B；引用 Raspberry Pi/Hailo/Jeff Geerling/Tom's Hardware |
| S17 | 4B model on a Jetson Orin Nano | Hive Benchmarks | https://viriansemail-sys.github.io/hive-cluster-benchmarks/benchmarks/2026-12-04-qwen3.5-4b-jetson-orin-nano-1-box | 2026-12-04 | 全文抓取 | Qwen3.5 4B Q4_K_M 2.7GB，llama.cpp CUDA JetPack 6：16.05 tok/s（无历史）、15.70（+4K）、14.71（+16K）；prefill 499.5/550.9/537.4；TTFT 1.04/8.38/31.45s；峰值 20.9W；冷加载 8.1s；Gemma 4 E2B 29.45 tok/s/18.0W | B；单板、单会话、3 次中位数，方法透明 |
| S18 | RKLLM benchmark.md | airockchip/rknn-llm（GitHub） | https://raw.githubusercontent.com/airockchip/rknn-llm/main/benchmark.md | 2026-12（文件） | 全文抓取 | RK3588/RK3576/RK3562/RV1126B 的 Qwen3.5 0.8B/2B/4B、Gemma 4 E2B、Qwen3-VL 2B/4B、DeepSeek-OCR 3B、LFM2.5-VL 450M 的 prefill/decode/峰值内存；多模态编码器/预填充/解码 | A；官方基准，RKLLM 2.0.0，64 token 输出，3 次中位数 |
| S19 | Qwen3.5 Local Inference Benchmark Results: 4 Machines × 5 Engines | BAEM1N.DEV | https://baem1n.dev/en/posts/llm-bench-03-results-tables/ | 2026-04-16 | 全文抓取 | M5 Max 128GB/546 GB/s、3090×2 48GB/936 GB/s、DGX Spark 128GB/273 GB/s、Ryzen AI Max+ 395 96GB/256 GB/s；Qwen3.5 9B/27B/35B-A3B/122B-A10B Q4_K_M/Q8_0；prefill 1K–128K；引擎对比（MLX/llama.cpp/Ollama/vLLM/Lemonade）；MoE 效率；OOM | B；冷 prefill、随机 nonce、重启、5 次中位数；部分数据为 2026-04 版本 |
| S20 | Qwen3.5-9B / Qwen3.5-4B on RTX 4090 | llamabench.ai | https://llamabench.ai/browse/rtx4090/qwen3-5-9b；https://llamabench.ai/browse/rtx4090/qwen3-5-4b | 2026-12 | 全文抓取 | 9B：137 tok/s decode、9,589 prefill、UD-Q4_K_XL、f16 KV、0.5K；4B：211 tok/s、12,459 prefill | B；社区提交（n=1），条件标注完整 |
| S21 | Qwen3.5 9B on RTX 4090（多来源） | modelsthatrun.dev / Local LLM Advisor / RigBase / localllmadvisor | https://modelsthatrun.dev/models/qwen3-5；https://localllmadvisor.com/can-run/qwen3-5-9b-on-rtx-4090-24gb.html；https://getrigbase.com/can-i-run/qwen3-5-9b-on-rtx-4090 | 2026-11/12 | 搜索摘要 | 140 tok/s、TTFT 68.8ms、5.6GiB（8K）、Q4_K_M；Q8_0 95.1 tok/s、prefill 9,850、10.1/23GB；137.6 tok/s | B/C；均为摘要，未抓全文；数值与 llamabench 一致（137–144 区间） |
| S22 | Small model benchmarks: Mac mini M4 24 GB | L'Atlas | https://latlas.dev/en/benchmarks/mac-mini-m4-24gb | 2026-12-07 | 全文抓取 | Gemma 4 E4B 45.3/35.7 tok/s（Ollama/MLX）、9.4GB；Qwen3.5 4B 29.4/39.8、4GB；Qwen3.5 9B 24.7/22.2、7.6GB；prefill 512/2048/8192；加载时间 | B；Ollama 0.xx、16K ctx、3 次中位数；硬件 M4 10 核 24GB |
| S23 | Qwen3.5 9B GPU Benchmarks, tok/s, VRAM & Best GPU | GPU Battle | https://gpubattle.com/guides/qwen3-5-9b-gpu-benchmarks | 2026（搜索日期） | 搜索摘要（页面 502，未抓全文） | 5090 229.8 tok/s/12,839 prefill/1.02 tok/W/224.3W；4090 144.3/10,846.5/0.71/203.5W；3060 57.3/1,997.4/0.43/132.5W | C；仅摘要，未取全文；数值与 llamabench/modelsthatrun 一致，采用为第三方实测 |
| S24 | LFM3-1.7B on a 6 GB GPU and on a CPU-only laptop | Rubén Salas | https://rubensalas.dev/en/recipes/LFM3-1.7B | 2026-12-16 | 全文抓取 | RTX 3050 6GB：Q4_K_M 120 tok/s（92@32K）、prefill ~4,450、128K 显存 2,884 MiB、262K 4,547 MiB；CPU i7-13620H：37 tok/s（15@32K）、prefill 153、内存 2.6GB；KV 12 KiB/token；Q8_0 1.85GB/KL 0.003；Q4_K_M 1.10GB/KL 0.117；QAD-Q4_0 1.05GB/KL 0.186；许可证 LFM Open License v1.0（年收入 <$10M 可商用） | B；方法透明，含脚本/原始数据；llama.cpp b11940 |
| S25 | MiniCPM5-15B-A2.5B on a 24 GB card: 180 tok/s at 4k, 116 at 126k | LLM Research | https://llmresearch.net/threads/minicpm5-15b-a2-5b-on-a-24-gb-card-180-tok-s-at-4k-116-at-126k-tokens.327/ | 2026-12-07 | 全文抓取 | Q4_K_M 8.49GiB；28 块/160 专家/16 激活/2 KV 头/128 宽；28 KiB/token；4090：4K prefill 9,062、180 tok/s、10,462 MiB；32K 6,754/180/11,272；126K 2,785/116/14,061；Q8_0 5,171/155/16,870、6,093/118/17,681、2,767/82/20,469；CPU 回退 17.2 tok/s；加载 4.5s/8.6s；单次噪声 245/174/180/183 | B；单卡、llama.cpp b13030 CUDA、greedy；作者自述未测质量 |
| S26 | MiniCPM5-15B-A2.5B 模型卡 | OpenBMB / Hugging Face | https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B | 2026-11 | 二手引用（S25 引用） | 手机 52 tok/s（无内存限制）、约 3GB 时 30 tok/s；Apache-2.0 | A（模型卡）；手机数据为厂商口径 |
| S27 | DeepSeek V4.1 Flash API Pricing | CostPerPrompt | https://costperprompt.com/models/deepseek-deepseek-v4-1-flash | 2026-12-28 | 全文抓取 | 输入 $0.05/M、输出 $0.24/M、缓存输入 $0.018/M、1M 上下文；12-26 从 $0.13/$0.59 降价；109 天内 51 次调价；示例负载成本 | C；聚合站，建议与 DeepSeek 官方定价页交叉核对 |
| S28 | Qwen3.5-35B-A3B API Pricing | CostPerPrompt | https://costperprompt.com/models/qwen-qwen3-5-35b-a3b | 2026-12-28 | 全文抓取 | 输入 $0.14/M、输出 $1.00/M、缓存 $0.05/M、262K 上下文；148 天内 17 次调价 | C；同上 |
| S29 | Qwen3 14B API Pricing | CostPerPrompt | https://costperprompt.com/models/qwen-qwen3-14b | 2026-12-28 | 全文抓取 | 输入 $0.12/M、输出 $0.24/M、41K 上下文 | C；同上 |
| S30 | TrendForce DRAM 价格预测（经 The Local Bench 引用） | TrendForce | https://www.trendforce.com/presscenter/news/20260202-12911.html；https://www.trendforce.com/presscenter/news/20260930-13258.html；https://www.trendforce.com/presscenter/news/20261127-13327.html | 2026-02-02/09-30/11-27 | 二手引用（S02） | 2026Q1 传统 DRAM 合约价 +90%–95%；Q4 +10%–15%；2027 年继续上涨、2028 年下跌（基准情形） | C；原始报告未抓全文，经 thelocalbench 转述 |
| S31 | Qwen3 8B 硬件榜单（GPU） | The Local Bench | https://thelocalbench.com/hardware/type/gpu | 2026-12-25 | 全文抓取 | Qwen3 8B：5090 172、4090 97、7900 XTX 92、5080 92、3090 90、5070 Ti 86、4080 Super 71、5070 65、9070 XT 62、B580 44、5060 Ti 43、3060 35、4060 Ti 28、9060 XT 31 tok/s（估算） | C；带宽公式估算，非全部实测 |
| S32 | Desktops 榜单 | The Local Bench | https://thelocalbench.com/hardware/type/desktop | 2026-12-25 | 全文抓取 | Qwen3 30B-A3B：M5 Ultra 147、M5 Max 128GB 101、M5 Max 36GB 84、DGX Spark 56、Framework 128GB 54、GMKtec 64GB 54、M4 Pro 48GB 56、M4 16GB — | C；估算为主 |
| S33 | Jetson FAQ（价格表） | NVIDIA Developer | https://developer.nvidia.com/embedded/faq | 2026-11/12 | 二手引用（S03/S15） | Jetson 模块/套件官方价格 | A；原始页面未直接抓取，经 Physical AI Lab 转述 |
| S34 | Raspberry Pi AI HAT+ 2 产品页 | Raspberry Pi | https://www.raspberrypi.com/products/ai-hat-plus-2/ | 2026-12-28 | 二手引用（S16） | $200；Hailo-10H；8GB | A；原始页面未直接抓取 |
| S35 | AI HATs 文档 | Raspberry Pi | https://www.raspberrypi.com/documentation/accessories/ai-hat-plus.html | 2026-12 | 二手引用（S16） | 模型上限约 6B；仅 Pi 5；2048 上下文；A8W4 | A；原始页面未直接抓取 |
| S36 | Hailo Model Zoo GenAI | Hailo（GitHub） | https://github.com/hailo-ai/hailo_model_zoo_genai | 2026-12 | 二手引用（S16） | 模型速度/大小/TTFT；HailoRT 5.1.1 vs 5.5.0 差异 | A；原始 repo 未直接抓取 |
| S37 | Intel AI/ML Toolchain Research（Core Ultra 7 258V） | lhl（GitHub） | https://github.com/lhl/intel-inference | 2026-12-17 | 全文抓取（截断） | 258V/Arc 140V/32GB：Llama-3.2-1B Q4_K_XL 2,063 pp/48.5 tg；LFM2.5-1.2B Q4_K_XL 2,222/59.9；OpenVINO GPU Llama-3.2-1B TTFT 157.8ms/32.2 tok/s；NPU Llama-3.2-1B 867ms；Whisper large-v3-turbo GPU 954ms/NPU 614ms；Qwen3.5-0.8B 在 OpenVINO/vLLM 失败 | B；单机、Vulkan、llama-bench -fa 1、5 次；TTY vs 桌面差异 |
| S38 | LFM3-1.7B Q8_0 on llama.cpp（Arc Pro B70） | Intelinside.ai | https://intelinside.ai/results/290 | 2026-11-23 | 搜索摘要 | LFM3-1.7B Q8_0 1.72GB，128K ctx：181 tok/s、prompt 258 tok/s、TTFT 89ms | C；仅摘要，未抓全文 |
| S39 | Core Ultra 7 258V + Qwen3.5 35B-A3B IQ4_XS | RigBase | https://getrigbase.com/builds/thinkpad-x1-carbon-gen13-arc-140v-lunar-lake-qwen35-35b-a3b-vulkan | 2026-11-21 | 搜索摘要 | 25.6 tok/s（Vulkan）、22.3@8K；32GB | C；仅摘要 |
| S40 | More AI, Less Memory: Optimizing LLMs on Advantech AIR-030 with Jetson AGX Orin and JetPack 7.2.1 | Advantech | https://test.advantech.com/en/resources/industry-focus/more-ai-less-memory-optimizing-llms-on-advantech-air-030-with-nvidia-jetson-agx-orin-and-jetpack-721 | 2026-11-23 | 全文抓取 | Qwen3.5 9B：BF16 9.99→Q4_K_M 22.80 tok/s，18.2→6.0GB；27B 1.71→7.49 tok/s，53.3→16.7GB；Nemotron-3-Nano-4B 18.61→41.15 tok/s，8.7→3.5GB；JetPack 7.2.1、CUDA 13.2.1、llama.cpp | B；厂商（Advantech）测试，条件明确 |
| S41 | Raspberry Pi 5 LLM Benchmarks | ai-tier | https://ai-tier.com | 2026-10-27 | 全文抓取 | Pi 5 16GB，Q4_K_M，4096 ctx，10 次平均：Qwen3.5 0.8B/2B/4B/9B、Qwen3-4B/8B、Gemma 4 E2B/E4B、LFM3-1.7B、MiniCPM5 2B 等的输出/提示速度、TTFT、内存 | B；方法透明（固定 prompt、10 次平均）；快照 2026-10-27 |
| S42 | Raspberry Pi's new AI HAT adds 8GB of RAM for local LLMs | Jeff Geerling | https://www.jeffgeerling.com/blog/2026/raspberry-pi-ai-hat-2/ | 2026-01 | 二手引用（S16） | Pi 5 8GB CPU vs AI HAT+ 2 同模型对比；整机 7.1W vs 12.3W | B；原始页面未直接抓取，经 S16 转述 |
| S43 | CostPerPrompt（API 价格跟踪总） | CostPerPrompt | https://costperprompt.com | 2026-12-28 | 全文抓取（模型页） | 模型价格、历史、负载示例 | C |
| S44 | NVIDIA DGX Spark Price Change Announcement | NVIDIA Developer Forums | https://forums.developer.nvidia.com/t/2-23-2026-price-change-announcement/361713 | 2026-02-23 | 二手引用（S02） | DGX Spark 从 $3,999 涨到 $4,699（2026-02），后到 $6,950（2026-10） | A；原始帖子未直接抓取 |
| S45 | Apple Newsroom: Mac mini with M4/M4 Pro | Apple | https://www.apple.com/newsroom/2024/10/apples-new-mac-mini-is-more-mighty-more-mini-and-built-for-apple-intelligence | 2024-10-29 | 二手引用（S02/S05） | Mac mini M4 $599 起、M4 Pro $1,399 起；M4 120 GB/s、M4 Pro 273 GB/s | A；发布价，非 2026 现价 |
| S46 | Qwen3.5-9B on Jetson AGX Orin 64 GB — Speed and settings | vramladder | https://vramladder.com/gpu/jetson-agx-orin-64gb/qwen3-5-9b | 2026-12-12 | 搜索摘要 | Qwen3.5-9B Q4_K_M（5.68GB）在 AGX Orin 64GB 上估算约 23 tok/s（空上下文）、22 tok/s（16K 平均） | C；估算值，用于与 S40 交叉验证；未抓全文 |
| S47 | Benchmark data for Qwen3.5-9B (Q4_K_S) on NVIDIA Jetson AGX Orin 64GB | araoai | https://araoai.com/en/r/Qwen3.5-9B/NVIDIA%20Jetson%20AGX%20Orin%2064GB/Strata/Q4_K_S | 2026-10-15 | 搜索摘要 | decode 76.44 tok/s、prefill 335.52 tok/s、TTFT 1.96s（Ollama/Strata，Q4_K_S） | C；与 S40 的 22.80 tok/s 冲突，待复核；未抓全文 |
| S48 | 32k context on a 24 GB card costs 1 GiB, not 6: measured on a 4090 | LLM Research | https://llmresearch.net/threads/32k-context-on-a-24-gb-card-costs-1-gib-not-6-measured-on-a-4090.321/latest | 2026-12-14 | 搜索摘要 | Qwen3.5-9B 32 块中 8 块带注意力 KV（4 KV head、宽 256）、24 块为 SSM；32K 上下文 KV 约 1 GiB，而非按传统公式估的约 6 GiB | B/C；仅摘要，未抓全文；用于解释混合架构的 KV 账本 |

## 3. 价格快照说明

### 3.1 消费 GPU（2026-12）

- 主要采用 **The Local Bench 2026-12-25**（S02）的最低美国在售新卡价/二手成交价，以及 **Tom's Hardware 指数（经 UltraGamerZ 2026-12-23，S01）** 的交叉核对。
- 已知差异：
  - RTX 5090：S01 $6,999（12-23）vs S02 $7,000（12-25）vs 其他渠道 $6,899–$7,599；正文写“约 $7,000”。
  - RTX 5080：S01 $1,999 vs S02 $1,900；正文写“$1,900–$2,000”。
  - RTX 5070 Ti：S01 $1,399 vs S02 $1,450；正文写“$1,400–$1,450”。
  - RTX 5060 Ti 16GB：S01 $829 vs S02 $829（一致）。
  - Arc B580：S01 $729（Tom's 指数）vs S02 $500（Newegg 在售）；差异 46%；正文写“$500–$729”。
  - RTX 4060 Ti 16GB：S02 $959（Newegg 12-19）vs S06 $680（eBay 二手中位）；正文写新卡 $959，二手区间另注。
  - RTX 3060 12GB：S02 二手 $325 vs S06 $357；正文写“约 $325–$357”。
  - RTX 4090：S02 新卡 $4,799 vs S06/S02 二手 $3,249；正文分别标注。
- 所有价格为**美国市场、未税、未含运费**；中国市场需加 13% 增值税、进口关税/物流，实际价格可能高 20%–40%。

### 3.2 Jetson（2026-12）

- 采用 NVIDIA FAQ 价格表（经 S03/S04/S15 转述，2026-11-23 核对）：
  - 套件：Orin Nano Super $399、AGX Orin $3,499、AGX Thor $5,499。
  - 模组（1KU+）：Orin Nano 4GB $349、8GB $399；Orin NX 8GB $649、16GB $999；AGX Orin 32GB $1,799、64GB $2,999、Industrial $3,199；T4000 $2,999、T5000 $4,999。
- 2026-07 涨价前：Orin Nano 套件 $249、AGX Orin 套件 $1,999、Thor 套件 $3,499、T5000 $2,999、T4000 $1,999。
- 注意：模组价为 1,000 片以上建议价；单买模组/第三方整机通常更贵；套件不含 NVMe/额外配件。

### 3.3 Mac（2026-12）

- Mac mini M4 16GB/256GB 首发 $599（2024-10）；2026-05 Apple 停售 256GB、起价 $799；2026-06 苹果全线涨价（M4 mini $799、M4 Pro +$200）；2026-08 M6 取代 M4（16GB/256GB $899，Amazon $779）；2026-12 Best Buy 清库存 M4 16GB/256GB $649。
- Mac mini M4 Pro 24GB 首发 $1,399；2026-06 起 $1,599；48GB 配置 2025-03 OWC 报价 $1,999。
- Mac Studio：M4 Max 36GB $1,999、M3 Ultra 96GB $3,999（2025）；2026-08 由 M5 Max $2,499（36GB）、M5 Ultra $5,499（96GB）取代；M5 Max 128GB $5,399；M5 Ultra 512GB $22,299。
- 正文中“约 $4,700（M4 Max 128GB 发布配置价）”为按 Apple 历史配置价推算的估算，未直接核实；标“估算/待核实”。

### 3.4 边缘板卡（2026-12）

- Raspberry Pi 5 16GB：$385（2026-11，S10）；4GB/8GB 为按涨幅估算（待核实）。
- AI HAT+ 2：$200（S16/S34）；AI HAT+：$70/$110 发布价（2026 待核实）。
- RK3588：Orange Pi 5 Plus 16GB $390（S11，经销商）；其他 RK3588 板卡/RK3576/RK1820 价格待核实。
- Qualcomm RB3 Gen 2、Rubik Pi 3、Hailo-10H M.2、STM32N6、ESP32-S3：表中价格为估算或待核实，已在正文标注。

### 3.5 云 GPU（2026-12）

- 采用 EverXCloud 2026-12-11 报告（S12）为主，Metarix 2026-12-18（S14）、Beam 2026-12-26（S13）交叉核对。
- 均为美国公开按需/抢占价、未税；不含存储、网络、CPU/内存（部分平台另计）、企业折扣/预留。
- 买 vs 租的 8,115 小时/16 个月来自 Metarix（S14），只算硬件，不含电/机房/人。

### 3.6 API 价格（2026-12）

- 采用 CostPerPrompt 2026-12-28 快照（S27/S28/S29）；该站为聚合跟踪，DeepSeek/Qwen 官方价可能不同。
- DeepSeek V4.1 Flash：$0.05/$0.24/$0.018（1M 上下文）；2026-12-26 从 $0.13/$0.59 降价。
- Qwen3.5-35B-A3B：$0.14/$1.00/$0.05（262K）；Qwen3 14B：$0.12/$0.24（41K）。
- 价格波动大，做预算时按 1.5–2 倍缓冲，并优先缓存/批量。

## 4. 仅取搜索摘要、未抓全文的来源

以下来源只读到搜索引擎返回的标题/摘要，未成功抓取全文；正文中已尽量用其他来源交叉验证，引用时请知悉：

- S05（MacRumors 涨价）、S06（dev.to 二手 GPU）、S08 部分（Petronella/oMLX/llamaperf）、S09（ComputingForGeeks 迷你主机）、S10（Engadget/Linuxiac）、S11（Maglev Parts）、S21 部分（modelsthatrun/localllmadvisor/RigBase）、S23（GPU Battle，页面 502）、S30（TrendForce，经 S02 转述）、S38（intelinside）、S39（RigBase）。
- 官方页面但经二手转述：S26（模型卡）、S33（NVIDIA FAQ）、S34/S35（Raspberry Pi 产品/文档页）、S36（Hailo repo）、S42（Jeff Geerling）、S44（NVIDIA 论坛）、S45（Apple Newsroom）。

## 5. 交叉验证与存疑

| 事项 | 冲突/存疑 | 处理 |
|---|---|---|
| RTX 5090 价格 | $6,899–$7,599（不同渠道/日期） | 正文写“约 $7,000”，并给区间 |
| Arc B580 价格 | $500（Newegg）vs $729（Tom's 指数） | 正文写“$500–$729” |
| Mac mini M4 16GB | $599（首发）/$649（Best Buy 清库存）/$799（Apple 涨价后）/$899（M6 新机） | 正文逐项标注 |
| AGX Orin 64GB 跑 Qwen3.5-9B | 22.80 tok/s（Advantech，Q4_K_M，llama.cpp）vs 76.44 tok/s（araoai，Q4_K_S，Ollama/Strata） | 采用保守值 22.80；76.44 标“待复核” |
| Raspberry Pi 5 16GB | $120（2025-01）→$385（2026-11） | 正文以 $385 为 2026-12 价 |
| Jetson 价格 | $249/$1,999/$3,499（2025–2026H1）→$399/$3,499/$5,499（2026-07 后） | 正文用新价，并注明旧价 |
| DeepSeek V4.1 Flash 价格 | 109 天 51 次调价；12-26 刚降价 | 正文用 12-28 快照，提示波动 |
| Qwen3.5-9B KV | 旧公式估 32K 约 6GB；实测/GGUF 头推算约 1GiB | 正文用 1GiB，并说明混合架构 |
| 4060 Ti 16GB 二手 vs 新卡 | $680（eBay 中位）vs $959（Newegg 新卡） | 正文分别标注 |
| 4090 租用中位 | $0.51（Beam，16 家）vs $0.64（EverXCloud，3 家） | 正文给 $0.17–$0.89、中位 $0.51–$0.64 |

## 6. 存档建议

- 将本文件与 `05-验证与记录/facts-hardware.md` 一并纳入版本控制；价格类数据建议每月更新一次，或在报告顶部标注“价格快照日期”。
- 对关键采购决策，保存询价截图/订单页/合同；对基准测试，保存原始 `llama-bench` 输出、`nvidia-smi`/`tegrastats` 日志、环境温度记录。
- 2026-12 的价格受内存短缺影响极大；若 2027 年市场变化，应优先更新 S01/S02/S03/S04/S10/S12/S27/S28，并重算 TCO 与盈亏平衡点。
