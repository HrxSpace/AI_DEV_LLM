# facts-hardware.md — 硬件、成本与性能事实核验记录

> 对应报告：`01-调研资料/10-硬件与成本.md`
> 对应来源：`06-来源存档/sources-hardware.md`
> 核验日期：2026-12-29
> 价格快照：2026-12-11 至 2026-12-28

## 0. 状态定义

| 状态 | 含义 |
|---|---|
| 官方规格 | 厂商官网/数据表/官方文档直接给出 |
| 官方基准 | 厂商自己发布的测试结果（注明引擎/精度） |
| 第三方实测 | 独立第三方有方法、条件、可复现数据的测试 |
| 二手转述 | 官方或第三方数据经另一篇文章转述，未直接抓原始页 |
| 估算 | 本文按公式/带宽比例推算，标“≈/约” |
| 待核实 | 检索不到可靠来源，或来源相互矛盾 |
| 存在冲突 | 多个来源数值不一致，已给出取舍 |

---

## 1. 价格类事实（2026-12）

| ID | 事实 | 数值 | 来源 | 状态 | 备注 |
|---|---|---|---|---|---|
| F01 | 2026Q1 传统 DRAM 合约价涨幅 | 环比 +90%–95% | S30（经 S02 转述） | 二手转述 | TrendForce 预测；Q4 再 +10%–15%；2028 年才回落（基准情形） |
| F02 | RTX 5090 价格 | 首发 $1,999；2026-12-23 $6,999；12-25 $7,000（+250%） | S01/S02 | 存在冲突 | 不同渠道 $6,899–$7,599；正文写“约 $7,000” |
| F03 | RTX 5080 价格 | 首发 $999；2026-12 $1,900–$1,999（+90%–100%） | S01/S02 | 存在冲突 | 正文写“$1,900–$2,000” |
| F04 | RTX 5070 Ti 价格 | 首发 $749；2026-12 $1,399–$1,450（+87%–94%） | S01/S02 | 存在冲突 | 正文写“$1,400–$1,450” |
| F05 | RTX 5060 Ti 16GB 价格 | 首发 $429；2026-12 $829（+93%） | S01/S02 | 一致 | 8GB 版 $379→$529（+40%） |
| F06 | RTX 4090 价格 | 首发 $1,599；2026-12 新卡 $4,799；二手约 $3,249 | S02/S06 | 存在冲突 | 新卡/二手分别标注；新卡为停产后尾货 |
| F07 | RTX 4060 Ti 16GB 价格 | 首发 $499；2026-12 新卡 $959（+92%）；二手约 $680 | S02/S06 | 存在冲突 | 正文分别标注新卡/二手 |
| F08 | RTX 3060 12GB 二手价 | $325（S02，12-25）/$357（S06，12-26） | S02/S06 | 存在冲突 | 正文写“约 $325–$357”；注意 8GB/12GB 混卖 |
| F09 | RTX 3090 24GB 二手价 | $1,324（12-25） | S02 | 第三方实测 | 24GB 最低门槛；矿卡风险 |
| F10 | RX 7900 XTX 价格 | 首发 $999；2026-12 $1,544 | S02 | 第三方实测 | 24GB，960 GB/s |
| F11 | RX 9070 XT 价格 | 首发 $599；2026-12 $1,000–$1,045 | S02/S01 | 存在冲突 | 正文写“$1,000–$1,045” |
| F12 | Arc B580 价格 | 首发 $249；2026-12 $500（S02）/$729（S01） | S01/S02 | 存在冲突 | 正文写“$500–$729” |
| F13 | Arc Pro B50/B60/B70 价格 | $600 / $1,000 / $1,820 | S02 | 第三方实测 | 12-25 新卡最低价 |
| F14 | RTX PRO 5000/6000 价格 | $8,200 / $16,000 | S02 | 第三方实测 | 48GB/96GB，专业卡 |
| F15 | Jetson Orin Nano Super 套件价格 | $399（2026-07 涨价；原 $249） | S03/S15 | 二手转述 | 涨价 +60%；旧教程价已过时 |
| F16 | Jetson AGX Orin 套件价格 | $3,499（原 $1,999） | S03 | 二手转述 | +75% |
| F17 | Jetson AGX Thor 套件价格 | $5,499（原 $3,499） | S03/S04 | 二手转述 | +57% |
| F18 | Jetson T5000/T4000 模组价格 | $4,999 / $2,999（1KU+） | S03/S04 | 二手转述 | 原 $2,999/$1,999；T4000 无套件 |
| F19 | Jetson Orin NX/AGX Orin 模组价格 | NX 8GB $649、16GB $999；AGX 32GB $1,799、64GB $2,999 | S03 | 二手转述 | 1KU+；单买更贵 |
| F20 | Raspberry Pi 5 16GB 价格 | $385（2026-11；原 $120） | S10 | 二手转述 | 第三次涨价；4GB/8GB 待核实 |
| F21 | Raspberry Pi AI HAT+ 2 价格 | $200（首发 $130，2026-04 +$50） | S16/S34 | 二手转述 | 2026-12-28 产品页 $200 |
| F22 | Orange Pi 5 Plus 16GB 价格 | $390（经销商） | S11 | 二手转述 | 发布价 $129（低配） |
| F23 | Intel N150 16GB/500GB 迷你主机价格 | 中位 $349；区间 $280.79–$549.99 | S09 | 二手转述 | 15 条 Amazon 美国在售；12 月其他跟踪器 $259–$399 |
| F24 | Ryzen 7 8845HS 32GB 迷你主机价格 | 中位 $935 | S09 | 二手转述 | 11-06 数据；16GB 约 $650–$750（估算） |
| F25 | 128GB 统一内存盒子价格 | GMKtec EVO-X2 128GB $3,650；64GB $2,199.99；Framework 128GB $3,449；Bosgame M5 128GB $3,699 | S02/S07 | 第三方实测 | 2026-12-25 |
| F26 | Mac mini M4 16GB 价格 | 首发 $599；2026-05 停售 256GB、起价 $799；2026-12 Best Buy 清库存 $649；M6 新机 $899 | S02/S05/S07 | 存在冲突 | 正文逐项标注；Apple 官方价需复核 |
| F27 | Mac mini M4 Pro 价格 | 24GB 首发 $1,399 → 2026-06 $1,599；48GB $1,999（OWC 2025-03） | S02/S05 | 二手转述 | 48GB 为停售前报价 |
| F28 | Mac Studio 2026 价格 | M5 Max 36GB $2,499、128GB $5,399；M5 Ultra 96GB $5,499、512GB $22,299 | S02/S07 | 第三方实测 | 2026-08 发布；M4 Max/M3 Ultra 已被取代 |
| F29 | DGX Spark 价格 | 首发 $3,999 → 2026-02 $4,699 → 2026-10 $6,950 | S02/S44 | 二手转述 | 三次涨价；NVIDIA Marketplace 12-25 $6,950 |
| F30 | H100 SXM 云租价格 | 按需 $3.20–$8.07，中位 $4.35；抢占中位 $2.27 | S12 | 第三方实测 | 12 家云、12-11；AWS $6.88、CoreWeave $8.07、Runpod $4.39 |
| F31 | 其他云 GPU 价格 | H200 $5.00；B200 $8.99；B300 $10.75；A100 $1.49；L40S $1.52；4090 $0.64；5090 $1.02 | S12 | 第三方实测 | 按需中位，12-11；与 S13/S14 有差异，正文给区间 |
| F32 | DeepSeek V4.1 Flash API 价格 | 输入 $0.05/M、输出 $0.24/M、缓存 $0.018/M；1M 上下文 | S27 | 第三方实测（聚合） | 2026-12-26 从 $0.13/$0.59 降价；109 天 51 次调价 |
| F33 | Qwen3.5-35B-A3B API 价格 | 输入 $0.14/M、输出 $1.00/M、缓存 $0.05/M；262K 上下文 | S28 | 第三方实测（聚合） | 148 天 17 次调价 |
| F34 | Qwen3 14B API 价格 | 输入 $0.12/M、输出 $0.24/M；41K 上下文 | S29 | 第三方实测（聚合） | 价格稳定 |
| F35 | H100 购买价/回本 | 新卡约 $31,000；8×HGX $250k–$320k；按 $4.39/h 约 8,115h 回本 | S14 | 二手转述 | 只算硬件，不含电/机房/人 |
| F36 | GPU 街价整体情况 | 2026-12-23 跟踪的 13 款在售卡全部高于 MSRP | S01 | 第三方实测 | 涨幅 +40% 至 +250% |

---

## 2. 规格类事实

| ID | 事实 | 数值 | 来源 | 状态 | 备注 |
|---|---|---|---|---|---|
| F37 | Jetson Orin Nano Super 规格 | 8GB LPDDR5、102 GB/s、67 TOPS INT8 稀疏、7–25W、6 核 A78AE、1024 核 Ampere GPU | S03/S15/S17 | 官方规格（经转述） | Super 模式 GPU 1020MHz、CPU 1.7GHz |
| F38 | Jetson Orin NX 16GB 规格 | 16GB、102.4 GB/s、157 TOPS、10–40W | S03/S15 | 官方规格（经转述） | NX 8GB 为 117 TOPS |
| F39 | Jetson AGX Orin 64GB 规格 | 64GB、204.8 GB/s、275 TOPS、15–60W | S03/S18 | 官方规格（经转述） | 32GB 为 200 TOPS、15–40W |
| F40 | Jetson Thor T5000/T4000 规格 | T5000：128GB、273 GB/s、2070 FP4 TFLOPS 稀疏、40–130W；T4000：64GB、273 GB/s、1200 TFLOPS、40–70W | S04 | 官方规格（经转述） | 注意 FP4 稀疏口径，不可与 Orin INT8 直接比 |
| F41 | 独显带宽 | 4090 1008、5090 1792、3090 936、3060 360、4060 Ti 288、5060 Ti 448、5070 Ti 896、5080 960、7900 XTX 960、9070 XT 640、B580 456、B50 224 GB/s | S02/S31 | 官方规格/第三方 | 来自厂商规格与 thelocalbench 数据 |
| F42 | 独显 TDP | 4090 450W、5090 575W、3090 350W、3060 170W、4060 Ti 165W、5060 Ti 180W、5070 Ti 300W、5080 360W、7900 XTX 355W、9070 XT 304W、B580 190W | S02/S31 | 官方规格 | 整机需更大电源 |
| F43 | Apple 内存带宽 | M4 120、M4 Pro 273、M4 Max 546、M3 Ultra 819、M5 Max 614、M5 Ultra 1200 GB/s | S02/S07 | 官方规格 | M5 Max 基础 36GB 为 460 GB/s，128GB 为 614 GB/s |
| F44 | Mac mini M4 最大持续功耗 | 155W（整机） | S07 | 官方规格 | Apple 不公布芯片 TDP |
| F45 | Mac Studio M5 Ultra 最大持续功耗 | 480W（整机） | S07 | 官方规格 | 512GB 配置 |
| F46 | Strix Halo 内存带宽/功耗 | 256 GB/s、120W、128GB LPDDR5X-8000 | S02/S07/S19 | 官方规格/第三方 | Ryzen AI Max+ 395 |
| F47 | DGX Spark 内存带宽/功耗 | 273 GB/s、140W、128GB LPDDR5X | S02/S07 | 官方规格 | GB10 |
| F48 | Raspberry Pi 5 内存带宽 | 约 17.1 GB/s（LPDDR4X-4267 32-bit） | 由规格推算 | 估算 | 需以实际板卡测试为准 |
| F49 | AI HAT+ 2 规格 | Hailo-10H、40 TOPS INT4/20 TOPS INT8、8GB 独立内存、芯片典型 2.5W、A8W4、2048 上下文、仅支持 Pi 5 | S16/S34/S35 | 官方规格（经转述） | HailoRT 5.1.1（Pi 官方）vs 5.5.0（Hailo 最新） |
| F50 | RK3588 NPU/LLM 工具链 | 6 TOPS INT8 NPU；RKLLM 2.0.0；W8A8/W4A8/W4A16 | S18 | 官方规格/官方基准 | 模型列表受限；eMMC 慢 |
| F51 | Qwen3.5-9B 架构 | 32 层中 8 层带注意力（4 KV head、宽 256），24 层为 SSM；KV 约 32 KiB/token | S48（GGUF 头分析） | 第三方实测/分析 | 32K 上下文 KV 约 1GiB |
| F52 | Qwen3-8B KV | 36 层、8 KV head、宽 128；FP16 下 144 KiB/token；32K 约 4.5GiB | 由公开配置计算 | 估算 | 用于对比，不是实测 |
| F53 | MiniCPM5-15B-A2.5B 架构 | 28 块、160 专家/16 激活、2 KV head、128 宽、28 KiB/token；Q4_K_M 8.49GiB | S25/S26 | 第三方实测/官方模型卡 | 128K KV 约 3.5GiB |
| F54 | LFM3-1.7B 架构/KV | 13 卷积层 + 11 注意力层（6 全注意力）；KV 约 12 KiB/token；Q4_K_M 1.10GB；Q8_0 1.85GB | S24 | 第三方实测 | 262K 上下文 KV 约 3GiB；262K 可放进 6GB 卡 |
| F55 | Qwen3.5-4B/9B 权重体积 | 4B Q4_K_M 2.7GB；9B Q4_K_M 5.68GB、Q8_0 约 10.1GB | S17/S46/S21 | 第三方实测 | 含文件开销；5.68GB 来自 S46，Q8 10.1GB 为 16K 上下文总占用（S21） |
| F56 | Qwen3.5-4B 混合结构 | 4B 版本为 4.5B 参数（Ollama nvfp4 标签）；具体层结构未逐一核对 | S22 | 待核实 | 正文只用其权重体积/实测速度 |

---

## 3. 性能基准类事实

| ID | 事实 | 数值 | 来源 | 状态 | 备注 |
|---|---|---|---|---|---|
| F57 | RK3588 Qwen3.5-0.8B | W4A8 128 输入：prefill 677.32、decode 41.93 tok/s、峰值 793.96 MiB；W8A8 31.43；W4A16 41.66 | S18 | 官方基准 | RKLLM 2.0.0，64 token 输出 |
| F58 | RK3588 Qwen3.5-2B | W4A16 128 输入：prefill 345.13、decode 21.57 tok/s、峰值 1509.45 MiB | S18 | 官方基准 | 2048 输入 20.42 tok/s |
| F59 | RK3588 Qwen3.5-4B | W4A8 128 输入：prefill 214.46、decode 10.77 tok/s、峰值 2782.96 MiB；W8A8 6.61 | S18 | 官方基准 | W4A8 是甜点 |
| F60 | RK3588 Gemma 4 E2B | W4A8 128 输入：prefill 344.13、decode 17.76 tok/s、峰值 1624.59 MiB | S18 | 官方基准 | 2048 输入 14.39 tok/s |
| F61 | RK3588 DeepSeek-OCR 3B | W4A8 128 输入：prefill 457.90、decode 44.47 tok/s、峰值 2073.12 MiB | S18 | 官方基准 | 适合文档 OCR |
| F62 | RK3576 Qwen3.5-0.8B | W4A16 128 输入：prefill 286.44、decode 24.15 tok/s、峰值 674.23 MiB | S18 | 官方基准 | 4B 级无官方数据 |
| F63 | RK3562/RV1126B Qwen3.5-0.8B | RK3562 W8A8 8.56 tok/s；RV1126B W4A16 13.21 tok/s | S18 | 官方基准 | 只能跑 0.8B |
| F64 | Jetson Orin Nano Qwen3.5-4B | Q4_K_M：decode 16.05 tok/s、prefill 499.5 tok/s、TTFT 1.04s、峰值 20.9W、冷加载 8.1s | S17 | 第三方实测 | 3 次中位数；ctx 20,480 |
| F65 | Jetson Orin Nano 长上下文 | +4K 历史 15.70 tok/s/TTFT 8.38s；+16K 历史 14.71 tok/s/TTFT 31.45s | S17 | 第三方实测 | 生成速度仅降 8%，TTFT 线性增长 |
| F66 | Jetson Orin Nano Gemma 4 E2B | decode 29.45 tok/s（无历史）、27.29（最深）、TTFT 6.5s、18.0W | S17 | 第三方实测 | 同板对比 |
| F67 | Jetson Orin Nano Llama 3.2 3B | 43 tok/s（MLC 引擎） | S16/S03（NVIDIA 口径） | 官方基准 | 厂商最佳情况，非 llama.cpp |
| F68 | AGX Orin Qwen3.5-9B | BF16 9.99 tok/s/18.2GB → Q4_K_M 22.80 tok/s/6.0GB | S18 | 第三方实测（Advantech） | 与聚合站 76.44 tok/s 冲突，采用保守值 |
| F69 | AGX Orin Qwen3.5-27B | BF16 1.71 tok/s/53.3GB → Q4_K_M 7.49 tok/s/16.7GB | S18 | 第三方实测（Advantech） | 量化后 32GB 级平台可行 |
| F70 | RTX 4090 Qwen3.5-9B | decode 137–144 tok/s、prefill 9,589–10,846 tok/s、TTFT 68.8ms（512 prompt）、203.5W | S20/S21/S23 | 第三方实测 | 多来源一致 |
| F71 | RTX 4090 Qwen3.5-4B | decode 211 tok/s、prefill 12,459 tok/s | S20 | 第三方实测 | UD-Q4_K_XL，0.5K |
| F72 | RTX 4090 Qwen3.5-9B Q8_0 | decode 95.1 tok/s、prefill 9,850 tok/s、10.1/23GB | S21 | 第三方实测 | 128 token 生成 |
| F73 | RTX 3060 12GB Qwen3.5-9B | decode 57.3 tok/s、prefill 1,997.4 tok/s、132.5W | S23 | 第三方实测 | 仅摘要来源 |
| F74 | RTX 5090 Qwen3.5-9B | decode 229.8 tok/s、prefill 12,839.1 tok/s、224.3W | S23 | 第三方实测 | 仅摘要来源 |
| F75 | Mac mini M4 24GB 实测 | Qwen3.5-9B 24.7 tok/s；Qwen3.5-4B 29.4；Gemma 4 E4B 45.3；prefill 242.1/464.6/668.1 tok/s（512 prompt） | S22 | 第三方实测 | Ollama，16K ctx，3 次中位数 |
| F76 | Mac mini M4 16GB 实测 | Qwen3.5-9B Q4 约 18 tok/s | S08 | 第三方实测（摘要） | 未抓全文 |
| F77 | M5 Max 128GB 实测 | Qwen3.5-9B 75.9；35B-A3B 94.1；122B-A10B 42.9 tok/s（Q4_K_M） | S19 | 第三方实测 | 546 GB/s |
| F78 | Ryzen AI Max+ 395 实测 | 9B 32.6；35B-A3B 58.0；122B-A10B 22.9 tok/s（Q4_K_M） | S19 | 第三方实测 | 256 GB/s，120W |
| F79 | DGX Spark 实测 | 9B 36.8；35B-A3B 59.6；122B-A10B 21.7 tok/s（Q4_K_M） | S19 | 第三方实测 | 273 GB/s，140W |
| F80 | RTX 3090×2 实测 | 9B 117.6；35B-A3B 138.9（llama.cpp）；vLLM 35B 156.3 tok/s | S19 | 第三方实测 | 双卡层切，单流带宽不叠加 |
| F81 | MoE 相对 Dense 的优势 | 35B-A3B 在 M5 Max/3090×2/DGX/Ryzen AI 上均超过 9B Dense 18%–78% | S19 | 第三方实测 | 低带宽平台优势更大（Ryzen +78%） |
| F82 | Raspberry Pi 5 16GB 实测 | Qwen3.5-0.8B 15.1；2B 7.7；4B 3.4；9B 1.9 tok/s（Q4_K_M，4K ctx） | S41 | 第三方实测 | 10 次平均 |
| F83 | Raspberry Pi 5 Qwen3 系列 | Qwen3-4B 4.7；Qwen3-8B 2.4；Qwen3-1.7B 10.4；Qwen3-0.6B 28.4 tok/s | S41 | 第三方实测 | 同条件 |
| F84 | Raspberry Pi 5 Gemma 4/LFM3/MiniCPM5 | Gemma 4 E2B 7.4；E4B 3.5；LFM3-1.7B 10.3；MiniCPM5 2B 8.1 tok/s | S41 | 第三方实测 | 同条件 |
| F85 | Pi 5 CPU vs AI HAT+ 2 | Qwen2 1.5B 12.47 vs 8.25；Qwen2.5 1.5B 11.41 vs 6.864；R1-Distill 1.5B 10.99 vs 6.851；Llama 3.2 3B 5.55 vs 2.658 tok/s | S16 | 第三方实测（Geerling） | CPU 在所有模型上更快；HAT 峰值 7.1W vs 12.3W |
| F86 | Hailo-10H 模型速度 | Qwen2 1.5B 8.06；Qwen3 4B 2.07；Gemma 4 E2B 5.47；Llama 3.2 3B 2.67；Qwen3 1.7B 4.78 tok/s；TTFT 0.32–0.73s | S16 | 官方基准（经转述） | A8W4，2048 上下文；不同 HailoRT 版本 |
| F87 | MiniCPM5-15B-A2.5B on 4090 | Q4_K_M：4K 9,062 prefill/180 tok/s；32K 6,754/180；126K 2,785/116；Q8_0：4K 5,171/155；126K 2,767/82 | S25 | 第三方实测 | 10.5–20.5GiB 含桌面；单卡 |
| F88 | MiniCPM5 手机端 | iPhone 18 Pro Max 52 tok/s（无内存限制）、约 3GB 时 30 tok/s | S26 | 官方模型卡 | 厂商口径 |
| F89 | LFM3-1.7B 实测 | RTX 3050 6GB Q4_K_M：120 tok/s（92@32K）、prefill ~4,450；CPU i7-13620H：37 tok/s（15@32K）、prefill 153 | S24 | 第三方实测 | 128K/262K 上下文 |
| F90 | LFM3-1.7B on Arc Pro B70 | Q8_0：181 tok/s、prompt 258 tok/s、TTFT 89ms | S38 | 第三方实测（摘要） | 仅摘要 |
| F91 | Core Ultra 7 258V 实测 | Llama-3.2-1B Q4_K_XL：2,063 pp/48.5 tg；LFM2.5-1.2B：2,222/59.9；Qwen3.5-35B-A3B IQ4_XS 25.6 tok/s | S37/S39 | 第三方实测 | 32GB，Vulkan；TTY 比桌面快 15%–20% |
| F92 | Core Ultra 7 258V OpenVINO | Llama-3.2-1B TTFT 157.8ms、32.2 tok/s；NPU Llama-3.2-1B 867ms；Whisper large-v3-turbo GPU 954ms/NPU 614ms | S37 | 第三方实测 | Qwen3.5-0.8B 在 OpenVINO/vLLM 上失败 |
| F93 | RTX 4090 MiniCPM5 理论/实际 | 理论上限约 715 tok/s（Q4），实测 180（25%）；Q8 理论上限 379，实测 155（41%） | S25 | 第三方实测/计算 | MoE 路由/小矩阵开销 |
| F94 | 单次测量噪声 | MiniCPM5 Q4_K_M 4K prompt 四次：245/174/180/183 tok/s | S25 | 第三方实测 | 作者建议用 180 |
| F95 | AGX Orin Qwen3.5-9B 冲突值 | 76.44 tok/s、prefill 335.52、TTFT 1.96s（Q4_K_S，Ollama/Strata） | S47（搜索摘要） | 存在冲突 | 与 S40 的 22.80 差 3 倍；vramladder（S46）估算约 23 tok/s，支持 22.80；76.44 待复核 |
| F96 | 3090×2 Qwen3.5-9B 预填充 | 1K 3,258；4K 5,317；16K 6,244；64K 5,827；128K 4,952 tok/s | S19 | 第三方实测 | llama.cpp Q4_K_M |
| F97 | Ryzen AI Max+ 395 长上下文 | 9B prefill 1K 205、4K 278、16K 915、64K 159、128K 56 tok/s | S19 | 第三方实测 | 长上下文明显下降 |
| F98 | 4090 与 Orin Nano prefill 差距 | 4090 9B 10,846 tok/s vs Orin 4B 499.5 tok/s | S17/S23 | 第三方实测 | 不同模型，量级参考 |

---

## 4. 成本/能效/模型类事实（计算与估算）

| ID | 事实 | 数值 | 来源/方法 | 状态 | 备注 |
|---|---|---|---|---|---|
| F99 | 门店 16GB 迷你主机三年 TCO | 约 $590（硬件 $489 + 电 $49 + 运维 $150 − 残值 $98） | 本文计算 | 估算 | 25W、12h/天、$0.15/kWh；不含摄像头以外的门店改造成本 |
| F100 | Mac mini M4 16GB 三年 TCO | 约 $735 | 本文计算 | 估算 | 硬件 $649 + 电 $118 + 运维 $97 − 残值 $130；7×24 |
| F101 | RTX 4090 三年 TCO | 约 $6,333 | 本文计算 | 估算 | 硬件 $4,799 + 电 $1,774 + 运维 $720 − 残值 $960；7×24 |
| F102 | RTX 5090 三年 TCO | 约 $8,917 | 本文计算 | 估算 | 硬件 $7,000 + 电 $2,267 + 运维 $1,050 − 残值 $1,400；7×24 |
| F103 | H100 三年 TCO（云租） | 约 $117,077 | 本文计算 | 估算 | 租金 $4.35/h×730×3 + 电 $2,759；未含存储/网络 |
| F104 | Strix Halo 128GB 三年 TCO | 约 $3,941 | 本文计算 | 估算 | 硬件 $3,650 + 电 $473 + 运维 $548 − 残值 $730；7×24 |
| F105 | 工厂 100 台 Orin Nano 三年 TCO | 约 $60,095（方案 A） | 本文计算 | 估算 | 硬件 $47,900 + 电 $7,884 + 运维 $11,496 + 备件 $2,395 − 残值 $9,580 |
| F106 | 工厂 100 台 Orin NX 三年 TCO | 约 $158,867（方案 B） | 本文计算 | 估算 | 硬件 $134,900 + 电 $11,826 + 运维 $32,376 + 备件 $6,745 − 残值 $26,980 |
| F107 | 自建 vs DeepSeek Flash 回本 | 任何本地设备在 7×24 满负荷下都不如 DeepSeek V4.1 Flash | 本文计算 | 估算 | 基于 12-28 价格；不含质量差异 |
| F108 | 自建 vs Qwen3.5-35B API 回本 | Orin Nano 约 102%、Mac mini 约 108%、4090 约 117%、5090 约 103%、H100 约 156%、Strix 约 180% | 本文计算 | 估算 | 超过 100% 表示 7×24 也不如 API |
| F109 | 教师蒸馏 10 万条成本（DeepSeek） | 约 $50（含 1.3 倍重试） | 本文计算 | 估算 | 50M 输入 + 150M 输出；$0.05/$0.24 |
| F110 | 教师蒸馏 10 万条成本（Qwen3.5-35B） | 约 $204 | 本文计算 | 估算 | $0.14/$1.00 |
| F111 | 教师蒸馏 10 万条成本（Qwen3 14B） | 约 $55 | 本文计算 | 估算 | $0.12/$0.24 |
| F112 | 教师蒸馏本地 4090 电费 | 约 $4 | 本文计算 | 估算 | 52h × 450W × $0.15；不含硬件 |
| F113 | 租 4090 生成 150M token | 约 $33 | 本文计算 | 估算 | 52h × $0.64/h；按 800 tok/s 聚合吞吐 |
| F114 | LoRA SFT 4B（100k 样本）GPU 小时 | 4090 20–40h；H100 5–10h | 本文估算 | 估算 | 2K seq、2 epoch |
| F115 | 量化 4B GPU 小时 | 4090 1–3h；H100 0.5–1h | 本文估算 | 估算 | GPTQ/AWQ |
| F116 | 4090 跑 Qwen3.5-9B 每 token 能耗 | 1.41 J/token；0.39 Wh/1000 token；0.21 gCO2/1000 token（0.55 kg/kWh） | S23 + 本文计算 | 第三方实测/估算 | 203.5W/144.3 tok/s |
| F117 | Orin Nano 跑 Qwen3.5-4B 每 token 能耗 | 1.30 J/token；0.36 Wh/1000 token | S17 + 本文计算 | 第三方实测/估算 | 20.9W/16.05 tok/s |
| F118 | Pi 5 跑 Qwen3.5-0.8B 每 token 能耗 | 0.81 J/token；0.23 Wh/1000 token | S41 + 本文计算 | 第三方实测/估算 | 12.3W/15.1 tok/s |
| F119 | Pi 5 跑 Qwen3.5-4B 每 token 能耗 | 3.62 J/token；1.01 Wh/1000 token | S41 + 本文计算 | 第三方实测/估算 | 12.3W/3.4 tok/s |
| F120 | Pi 5 + AI HAT+ 2 跑 Qwen2 1.5B 每 token 能耗 | 0.86 J/token；0.24 Wh/1000 token | S16 + 本文计算 | 第三方实测/估算 | 7.1W/8.25 tok/s |
| F121 | Raspberry Pi 5 功耗 | 空闲 3.1W；CPU 负载 12.3W；AI HAT+ 2 负载峰值 7.1W | S16 | 第三方实测 | 整机墙插 |
| F122 | 2026-12 汇率 | 1 USD ≈ 7.2 CNY | 本文假设 | 估算 | 实际以当日汇率为准 |
| F123 | 碳强度 | 中国约 0.55 kgCO2/kWh；美国约 0.37；欧盟约 0.25 | 公开平均值（本文假设） | 估算 | 地区/年份差异大，需按当地数据 |
| F124 | 太阳能/电池估算 | Pi 5+HAT 6W→日 144Wh→约 48W 板+360Wh 电池；Orin 22W→528Wh→约 176W 板+1,320Wh 电池 | 本文计算 | 估算 | 4h 日照、0.75 效率、2 天自给、80% DoD |
| F125 | 100 台工厂云 API 对比 | DeepSeek V4.1 Flash 约 $6,066/3 年；Qwen3.5-35B 约 $22,082/3 年 | 本文计算 | 估算 | 100 路×1 帧/分钟×400 token |
| F126 | 门店云 API 对比 | 约 $2.6/3 年（30 事件/天×800 token） | 本文计算 | 估算 | 纯 token 成本 |
| F127 | 办公室云 API 对比 | 约 $3.3/3 年（5 万 token/天×250 天） | 本文计算 | 估算 | 纯 token 成本 |
| F128 | Orin Nano 7×24 三年 TCO | 约 $612（硬件 $479 + 电 $79 + 运维 $150 − 残值 $96） | 本文计算 | 估算 | 20W、$0.15/kWh；用于盈亏平衡表 |

---

## 5. 关键冲突与处理

| 冲突项 | 来源 A | 来源 B | 处理 |
|---|---|---|---|
| RTX 5090 街价 | $6,999（S01，12-23） | $7,000（S02，12-25）；其他 $6,899–$7,599 | 正文“约 $7,000”，给区间 |
| RTX 5080 | $1,999（S01） | $1,900（S02） | 正文“$1,900–$2,000” |
| RTX 5070 Ti | $1,399（S01） | $1,450（S02） | 正文“$1,400–$1,450” |
| Arc B580 | $729（S01，Tom's 指数） | $500（S02，Newegg） | 正文“$500–$729” |
| RTX 4060 Ti 16GB | $959 新卡（S02） | $680 二手（S06） | 正文分别标注新卡/二手 |
| RTX 3060 12GB | $325（S02） | $357（S06） | 正文“约 $325–$357” |
| Mac mini M4 16GB | $599 首发 / $799 Apple 涨价 / $649 Best Buy 清库存 / M6 $899 | — | 正文逐项标注，采购前复核 Apple 官网 |
| AGX Orin 9B | 22.80 tok/s（Advantech，Q4_K_M，llama.cpp） | 76.44 tok/s（聚合站，Q4_K_S，Ollama/Strata） | 采用保守值 22.80；76.44 标待复核 |
| 4090 租用中位 | $0.51（Beam，16 家） | $0.64（EverXCloud，3 家） | 正文给区间 $0.17–$0.89、中位 $0.51–$0.64 |
| DeepSeek V4.1 Flash | 12-26 前 $0.13/$0.59 | 12-26 后 $0.05/$0.24 | 正文用 12-28 快照，提示 51 次调价 |
| Qwen3.5-9B KV | 旧公式约 6GB（32K） | GGUF 头推算约 1GiB（32K） | 正文用 1GiB，并解释混合架构 |
| Jetson 价格 | 旧价 $249/$1,999/$3,499 | 2026-07 后 $399/$3,499/$5,499 | 正文用新价，注明旧价 |
| Raspberry Pi 5 16GB | $120（2025-01） | $385（2026-11） | 正文用 $385，注明涨幅 |
| 4090 新卡/二手 | $4,799 新卡（S02） | $3,249 二手（S06） | 正文分别标注 |
| H100 按需最低 | $4.39（Metarix，Runpod） | $3.20（EverXCloud，Thunder Compute） | 正文给 $3.20–$8.07、中位 $4.35 |
| B200 按需最低 | $7.69（Lambda） | $7.00（Hyperstack） | 正文给 $7.00–$14.38、中位 $8.99 |

---

## 6. 复现/复核命令

```bash
# 1. 基础硬件与内存通道
lscpu
free -h
sudo dmidecode -t memory | grep -E "Size|Speed|Locator"
lspci -vv | grep -E "LnkCap|LnkSta"

# 2. 内存/CPU/存储压力
sudo memtester 4G 3
sudo stress-ng --cpu 0 --vm 2 --vm-bytes 2G --timeout 600 --metrics-brief
sudo fio --name=rw --filename=/data/test.bin --size=2G --bs=1M --rw=write --numjobs=1
sudo fio --name=rr --filename=/data/test.bin --size=2G --bs=1M --rw=read --numjobs=1

# 3. LLM 基准（同模型/同量化/同上下文）
llama-bench -m model.gguf -ngl 99 -fa 1 -p 512 -n 128 -r 5
llama-bench -m model.gguf -ngl 99 -fa 1 -p 2048 -n 128 -r 3
llama-server -m model.gguf -ngl 99 -fa on --ctx-size 8192
curl -s http://127.0.0.1:8080/v1/chat/completions -H "Content-Type: application/json" \
  -d '{"model":"local","messages":[{"role":"user","content":"hello"}],"max_tokens":128}'

# 4. 确认 GPU/NPU 真的被使用
llama.cpp --list-devices
nvidia-smi
nvidia-smi --query-gpu=power.draw,temperature.gpu,clocks.sm --format=csv -l 5
tegrastats                    # Jetson
nvpmodel -q                   # Jetson 功耗模式
hailortcli fw-control identify  # Hailo
rocminfo / rocm-smi           # AMD
xpu-smi                       # Intel
dmesg | grep -i -E "error|throttle|fail"
sensors
```

**验收通过建议**：

- 30–60 分钟持续负载后吞吐 ≥ 首 5 分钟的 80%；温度 < 85°C（消费卡）/按 Jetson 规格；无 ECC/内核错误。
- PCIe 宽度/代数符合规格；内存双通道；NVMe 顺序读 >1.5GB/s（Pi 5 约 400–500MB/s 可接受）。
- 同模型/同量化/同上下文的 decode 与本文实测/估算区间偏差在 ±20%–30% 内；若偏差过大，先查 GPU 是否真被调用、是否 swap、是否降频、是否单通道。
- 记录设备型号/序列号/驱动/JetPack/RKLLM/HailoRT 版本、环境温度、测试日期。

---

## 7. 待核实清单

| 项 | 原因 | 建议 |
|---|---|---|
| RK1820 量产/价格/LLM 基准 | 2026-12 未检索到可靠来源 | 关注 Rockchip 官方发布/代理商 |
| Qualcomm RB3 Gen 2 / Rubik Pi 3 价格 | 官方价格页未检索到 | 询价 Thundercomm/Qualcomm 代理 |
| Hailo-10H M.2 独立模块价格 | 仅 AI HAT+ 2 价格可核实 | 查 Hailo 官方/代理商 |
| RTX 4070 Ti Super 2026-12 价格 | 已停售，无有效新卡报价 | 二手/尾货询价，注意保修 |
| RK3588 板卡实际内存带宽 | 依赖板级 LPDDR 配置 | 查板卡手册/实测 |
| Jetson Orin NX 16GB 的 4B/9B 实测 | 无同条件数据 | 用本文估算，采购前实测 |
| Jetson Orin Nano 的 0.8B/2B 实测 | 无同条件数据 | 同上 |
| AGX Orin 9B 的 76.44 tok/s | 与 22.80 冲突 | 用同一模型/引擎/量化复测 |
| Raspberry Pi 5 4GB/8GB 2026-12 价格 | 仅有 16GB 可靠价 | 查 Raspberry Pi 官网/授权经销商 |
| 中国区零售价 | 本文为美元折算 | 以京东/淘宝/代理商含税价为准 |
| DeepSeek/Qwen 官方 API 价 | 本文用聚合站 | 查官方定价页；注意 12-26 调价 |
| 中国区云 GPU 价格 | 本文用美国公开价 | 查阿里云/腾讯云/华为云 GPU 实例 |
| H100/B200 embodied 碳排 | 厂商未统一公开 | 查厂商 LCA/第三方研究 |
| Mac mini M4 128GB 等配置价 | 未逐一核实 | 查 Apple 官网/官翻 |
| 2027 年价格走势 | 不确定 | 关注 TrendForce/渠道价，按季度重算 TCO |

---

*本记录与 `sources-hardware.md` 配套使用。任何价格/性能结论在用于采购前，应以采购当日报价与同条件实测为准。*
