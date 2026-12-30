# 事实核验与计算记录：嵌入式与边缘端大模型部署

> 对应报告：`01-调研资料/05-嵌入式与边缘部署.md`
> 对应来源：`06-来源存档/sources-edge.md`
> 基准日期/核验日期：**2026-12-29**

## 0. 状态定义

| 状态 | 含义 |
|---|---|
| **A 官方确认** | 官方页面/README/模型卡/Hugging Face API/GitHub Raw 直接读取，数值明确 |
| **A\* 官方自报** | 厂商/项目官方发布但本次未独立复现（TOPS、价格、性能主张） |
| **M 官方实测** | 官方 benchmark，有测试条件说明（如 RKLLM 固定频率、64 输出） |
| **C 渠道/二手** | 零售商、代理商、第三方博客；仅用于时点价格或补充背景 |
| **P 论文** | 同行评议/预印本，理论或系统描述 |
| **D 推导/估算** | 本文按公式或文件大小推导，**需实测** |
| **U 待核实** | 本次未取得一级来源正文，或数值/口径存在冲突 |

## 1. 核验统计

- 事实条目：F01–F60（硬件 30、模型 16、工具 14）
- 推导/估算：D01–D12
- 待核实：U01–U20
- 关键结论：报告 §0/§1/§3 中的所有“实测”数字均来自 F16–F19（RKLLM）与 F09（Hailo）；“估算”均列在 D 类。
- 本次**未使用**任何 AI 生成的“厂商规格”作为唯一依据；无法核实的字段在报告表格中直接标“待核实”。

---

## 2. 硬件事实（F01–F30）

| 编号 | 事实 | 数值/结论 | 来源 | 状态 | 备注 |
|---|---|---|---|---|---|
| F01 | Jetson Orin Nano Super 开发套件规格 | 6×A78AE 1.7GHz；1024 CUDA + 32 Tensor；67 INT8 TOPS（稀疏）；8GB 128-bit LPDDR5 102GB/s；7/15/25W；SD + 外接 NVMe | E02 | A | 67 TOPS 为稀疏口径；稠密折算约 33.5 TOPS（D，按 2:4 稀疏） |
| F02 | Orin Nano Super 价格与能力 | US$249（原 US$499）；最高 1.7×；可跑至 8B（Llama-3.1-8B）；生命周期至 2032；JetPack 6.1 解锁 MAXN | E03 | A\* | 1.3–1.7× 与 8B 为 NVIDIA 官方主张；博客未给文本 tok/s 数值 |
| F03 | Jetson Orin NX 16GB | 157 TOPS（2026 规格页）；16GB 128-bit LPDDR5 102.4GB/s；10–25W | E04 | A | 2025 年公开资料为 100 TOPS；差异原因未核实（可能为新模式/口径） |
| F04 | Jetson AGX Orin 32GB / 64GB | 32GB：241 TOPS、32GB 256-bit LPDDR5 204.8GB/s；64GB：275 TOPS、64GB、204.8GB/s；系列 15–60W | E04 | A | 2025 年 32GB 为 200 TOPS；2026 页面数值变化，采购以当前 datasheet 为准 |
| F05 | Jetson AGX Thor 开发套件 | 2070 FP4 TFLOPS（稀疏）；2560 CUDA；14×Neoverse-V3AE 2.6GHz；128GB 256-bit LPDDR5X 273GB/s；40–130W；1TB NVMe | E05 | A | “FP4 TFLOPS”不是 INT8 TOPS，比较需换算/谨慎 |
| F06 | Jetson Thor 价格 | 发布价 US$3,499 | 媒体/发布资料 | U | 2026-12-29 NVIDIA 商店页抓取超时，未复核 |
| F07 | JetPack 7 | 支持 Orin 与 Thor；Linux 6.8；Ubuntu 24.04；Thor 用 SBSA、CUDA 13；JetPack 7.2 支持 Yocto | E06 | A | Orin Nano Super 的 25W 模式仍需 JetPack 6.1+（F02） |
| F08 | Hailo-10H（芯片） | 40 TOPS INT4 / 20 TOPS INT8；2.5W 典型；支持 LPDDR4/4X；工业 -40~85°C、车规 -40~105°C；主机 x86/ARM；OS Linux/Windows/Android；框架 TF/TFLite/Keras/PyTorch/ONNX | E07 | A | Hailo-10H 是芯片/模组，AI HAT+ 2 是树莓派板卡（F11） |
| F09 | Hailo-10H 实测（Qwen2-1.5B-Instruct） | TTFT 289ms（96 输入 token）；TPS 9.45；KV cache 2048 token；内存 1.2GB；权重 4bit 静态对称 | E08 | M | 单一模型/单一配置；HailoRT GenAI 提供 Ollama/OpenAI 兼容 REST API |
| F10 | 带宽墙的厂商分析 | 1B 模型 4bit 在 1 条 17GB/s LPDDR4X 上最高约 40 tok/s；4B 需约 4 倍带宽 | E09 | A\* | 工程分析，非独立实测；与本文公式一致 |
| F11 | Raspberry Pi AI HAT+ 2 | US$200；Hailo-10H；40 TOPS INT4；8GB 板载专用 RAM；视觉性能约等于 26 TOPS AI HAT+ | E10 | C | 官方产品页 403（E12）；数据来自 PiShop 渠道页 |
| F12 | Raspberry Pi AI HAT+ 13 / 26 TOPS | US$76.95 / US$119.95 | E10 | C | 同上；AI HAT+ 13/26 基于 Hailo-8L/8，主打视觉 |
| F13 | Raspberry Pi 5 价格与内存 | 16GB US$385；8GB US$175（2026-12-29）；LPDDR4X-4267；BCM2712 4×A76 2.4GHz | E11 | C | 价格受 2026 存储涨价影响；官方页 403 |
| F14 | Raspberry Pi 5 发布价 | 8GB US$80 / 16GB US$120（2025-01） | 公开资料 | U | 本次未取得官方发布页；仅用于对比“渠道价高于发布价” |
| F15 | RKLLM 2.0.0 能力 | 平台 RK3588/3576/3562/RV1126B；支持模型含 Qwen2/2.5/3/3.5、Gemma2/3/3n/4、Qwen3-VL、MiniCPM-V-2.6、DeepSeek-OCR、LFM2.5-VL-450M 等；W4A8/W4A16（RK3588）、混合精度、OpenAI 兼容 server；v1.x `.rkllm` 与 v2.0.0 不兼容 | E13 | A | 未列：Qwen3.6/3.8/4、MiniCPM5、LFM3；Qwen3.5 仅 benchmark 0.8B/2B/4B |
| F16 | RK3588 Qwen3.5-4B W4A8 | prefill 214.46 tok/s；decode 10.77 tok/s；峰值 2782.96MiB | E14 | M | 测试条件：128 输入/64 输出、固定频率、预热后 3 次中位；见 F57 |
| F17 | RK3588 Qwen3.5-2B/0.8B/4B W8A8 | 2B W4A16：345.13/21.57/1509.45MiB；0.8B W4A8：677.32/41.93/793.96MiB；4B W8A8：217.59/6.61/4480.25MiB | E14 | M | 同上 |
| F18 | RK3576 / RK3562 | RK3576 Qwen3.5-0.8B W4A16 286.44/24.15/674.23MiB；Gemma4-E2B 138.60/9.59/1472.23MiB；RK3562 Qwen3.5-0.8B W8A8 131.86/8.56/997.53MiB | E14 | M | 平台差异：RK3576 未见 W4A8；RK3562 仅 W8A8 |
| F19 | RK3588 多模态 Qwen3.5-0.8B | 图像编码 690ms（448×448，RKNN FP16）；prefill 754.01 tok/s；decode 31.51 tok/s | E14 | M | RK3576：815ms、261.76、23.91；多模态仅文本输入、视觉编码器另计 |
| F20 | RK1820 / RK1828 | 20 TOPS INT8；内置 2.5GB / 5GB 3D 堆叠 DRAM；M.2 2280；适配 RK3568/RK3576/RK3588/RK3572；INT4/INT8/INT16/FP8/FP16/BF16；RKNN 生态；厂商称 3B–7B | E15 | C | 代理商页面；价格未标；RKLLM 支持待核实（U07） |
| F21 | Radxa Fogwise AIRbox Q900 | Dragonwing IQ-9075；8×Kryo Gen6 2.36GHz；Adreno 663；双 Hexagon NPU 合计 200 TOPS（厂商口径）；36GB LPDDR5 6400MT/s + ECC；128GB UFS 3.1 | E16 | A\* | 200 TOPS 是 CPU+GPU+NPU 合计口径，不是单 NPU；功耗/价格未核实 |
| F22 | STM32N6 | Cortex-M55 800MHz（Helium）；Neural-ART 1GHz、最高 600 GOPS；N6x7 4.2MB 连续 SRAM | E17 | A | 面向 MCU 小模型；不能跑 0.5B+ LLM |
| F23 | Horizon RDK X5 | Sunrise 5；10 TOPS；8×Cortex-A55；4GB/8GB | E18 | C | Waveshare Wiki；价格未核实 |
| F24 | ESP32-P4 | 双核 RISC-V 最高 400MHz；AI 指令扩展；768KB SRAM + 8KB TCM；可选 PSRAM；LP 核 40MHz | E19 | A | 无独立 NPU |
| F25 | ESP32-S3 | 双核 Xtensa LX7 240MHz；512KB SRAM；向量指令；ESP-DSP/ESP-NN/ESP-WHO/ESP-Skainet | E20 | A | 无 NPU；仅 TinyML |
| F26 | Milk-V Jupiter | SpacemiT K1/M1；8×X60 RISC-V；RVA22/RVV1.0；2.0 TOPS（CPU 向量融合）；4/8/16GB LPDDR4X | E21 | A | “2 TOPS”不是独立 NPU |
| F27 | TensorRT-LLM for Jetson | 2024-11 起支持 Jetson AGX Orin；JetPack 6.1；v0.12.0-jetson 分支 | E22/E44 | A | 不支持 Orin Nano/NX 8GB；16GB NX 需自行验证 |
| F28 | TensorRT Edge-LLM | C++ 边缘运行时；Jetson/DRIVE/DGX Spark；0.12.1（2026-12）支持 Qwen4-35B-A3B、LFM3-1.7B；0.11/0.12 支持 Qwen3.8-27B、Gemma 4 全家、Qwen3-Omni；`trtedge` CLI、OpenAI 兼容 server | E23 | A | 与 TensorRT-LLM 是两个项目；Orin 支持需查 support matrix |
| F29 | Qualcomm RB3 Gen 2 / Rubik Pi 3 | QCS6490；平台称 12 TOPS 级；RB3 Gen 2 套件约 US$349、Rubik Pi 3 约 US$199 | E46 | U | 官方页抓取不完整；TOPS/价格为公开资料口径，未核实 |
| F30 | Synaptics Astra、Intel N100/N150、AMD Ryzen AI Max+ 395、Mac mini M4 Pro | Astra 内置 NPU（TOPS 未知）；N100/N150 无 NPU；Ryzen 395 128GB/256GB/s/50 TOPS；Mac mini 64GB/273GB/s | E48/E49/E52 | U | 未取得可解析的一级页面；报告标“待核实”，不用于关键结论 |

---

## 3. 模型事实（F31–F46）

| 编号 | 事实 | 数值/结论 | 来源 | 状态 | 备注 |
|---|---|---|---|---|---|
| F31 | Qwen3.5-4B 结构 | 4.66B；32 层；hidden 2560；8×(3×Gated DeltaNet→FFN + 1×Gated Attention→FFN)；GQA 4 KV head、head_dim 256；视觉编码器；上下文 262,144 原生、可扩至 1,010,000；Apache-2.0 | E30 | A | “4B”为语言模型参数口径；总 safetensors 4.660B（F32） |
| F32 | Qwen3.5 系列参数 | 0.8B 0.873B；2B 2.274B；4B 4.660B；9B 9.653B；27B 27.781B；35B-A3B 35.952B；均 Apache-2.0；创建 2026-02 | E31 | A | HF API `safetensors.total`；文件名与参数基本一致 |
| F33 | Qwen3 系列参数 | Qwen3-1.7B **2.032B**；Qwen3-4B 4.022B；Qwen3-8B 8.191B；Apache-2.0 | E31 | A | 注意 Qwen3-1.7B 实际 >1.7B |
| F34 | Qwen3.6/3.8/Qwen4 参数 | Qwen3.6-27B 27.781B；Qwen3.8-27B 27.781B；**Qwen4-35B-A3B 56.823B**；均 Apache-2.0；Qwen4 创建 2026-12-03，pipeline image-text-to-text | E31 | A | Qwen4 名称 35B 与总参数不符；config：256 experts、每 token 8、40 层、1M 上下文、视觉编码器 |
| F35 | Gemma 4 E2B/E4B | E2B：2.3B effective（5.1B with embeddings），BF16 5.12B；E4B：4.5B effective（8B with embeddings），BF16 8.00B；E2B/E4B 128K 上下文；文本+图像+音频；QAT；Apache-2.0 | E32/E33 | A | E2B 的 Q4 文件 3.12GB，大于 Qwen3.5-4B 的 2.55GB（F41） |
| F36 | MiniCPM5-15B-A2.5B | 15.0B 总参数；2.5B 激活（名称）；稀疏 MoE，16 experts/token；面向端侧 agent；Apache-2.0；2026-11-18 | E34 | A | 有 GGUF（Q4 8.49GB）、LiteRT、MLX 版本 |
| F37 | MiniCPM-V-4.7-1B | 1.55B；Apache-2.0；单图/多图/视频；On-Device；Rockchip/Houmo/Intel/AMD/Arm day-0；支持 GGUF/BNB/AWQ、llama.cpp/Ollama | E35 | A | 1B 档视觉模型；Q4+mmproj 约 1.66GB（F41） |
| F38 | LFM3 系列 | LFM3-1.7B 1.728B；VL-2B 1.918B；Audio-2B 2.002B；Omni-2B 2.167B；LFM3-1.7B 256K 上下文、4bit 约 1GB；LFM Open License v1.0 | E36/E31 | A | 不是 Apache；商用需读条款 |
| F39 | Qwen3-ASR | 0.6B：0.938B；1.7B：2.349B；52 语言/方言（30 语言 + 22 中文方言）；流式/离线统一；Apache-2.0 | E37/E31 | A | 端侧无官方 RKNN/llama.cpp 路径（U15） |
| F40 | Kokoro TTS | 82M 参数；Apache-2.0 | E38 | A | 轻量 TTS；ARM RTF 为估算（D09） |
| F41 | GGUF 文件大小（Qwen3.5） | 0.8B：Q4_K_M 0.50GB / Q8_0 0.76GB / mmproj 0.19GB；2B：1.19/1.87/0.62GB；4B：2.55/4.17/0.63GB；9B：5.29/8.87/0.86GB；27B：15.59/26.63/0.86GB；35B-A3B：20.50/34.37/0.84GB | E41 | A | HF tree API 文件 size；mmproj 为 F16 |
| F42 | GGUF 文件大小（其他） | MiniCPM5-15B-A2.5B：8.49/14.87GB；MiniCPM-V-4.7-1B：0.63/1.01GB + mmproj 1.03GB（或 0.84GB）；LFM3-1.7B：1.02/1.72GB；LFM3-VL-2B：1.02/1.72 + 0.35GB；LFM3-Omni-2B：1.02/1.72 + 0.27GB；Granite 4.2 3B：2.09/3.63GB；Gemma4 E2B q4_0 3.12 + mmproj 0.92GB；E4B 4.80 + 0.92GB | E41 | A | Gemma 4 为 QAT q4_0 文件 |
| F43 | GGUF 文件大小（Qwen3 / 3.6 / 3.8） | Qwen3-1.7B：1.03/1.71GB；Qwen3-4B：2.33/3.99GB；Qwen3-8B：4.68/8.11GB；Qwen3.6-27B：15.66/26.63GB；Qwen3.8-27B：15.43/27.05GB | E41 | A | Qwen3.8 的 Q4 为 UD-Q4_K_M |
| F44 | MiniCPM5 多运行时 | 有 GGUF、LiteRT、MLX、GPTQ、DSpark 版本（HF 仓库列表） | E34 | A | 平台/精度支持需逐仓库确认 |
| F45 | LFM3 部署生态 | GGUF、MLX 4/5/6/8bit、NVFP4、ONNX；llama.cpp/Ollama/LM Studio；LFM3-1.7B 不适合 agentic coding/复杂多步推理（模型卡） | E36/E41 | A | 小模型能力边界，选型时注意 |
| F46 | Qwen3.5 多模态与上下文 | 原生 image-text-to-text；视频预处理配置存在；262,144 上下文、可扩至 1,010,000；混合注意力降低 KV 增长 | E30 | A | 视频端侧性能未测（U15） |

---

## 4. 工具链事实（F47–F60）

| 编号 | 事实 | 数值/结论 | 来源 | 状态 | 备注 |
|---|---|---|---|---|---|
| F47 | LiteRT-LM | v0.21.0；Android/iOS/Web/桌面/IoT（含 Raspberry Pi）；`.litertlm`；Gemma 4 全家（E2B/E4B/12B/26B-A4B/31B）、Qwen4-35B-A3B（1M 上下文）、EmbeddingGemma；GPU/NPU；CLI；Gemma4 E4B MTP 可在 Raspberry Pi 跑 | E24 | A | 模型需 `.litertlm` 打包；Qwen 小尺寸不在主推列表 |
| F48 | ExecuTorch | `.pte`；后端 XNNPACK/Core ML/Qualcomm/MediaTek/Cortex-M/Arduino 等；LLM 支持量化、长上下文、工具调用、投机解码、实验性 OpenAI 兼容 server；选择性编译 | E25 | A | 导出 LLM 可用 Optimum ExecuTorch，也可自定义 |
| F49 | ExecuTorch 论文 | arXiv:2605.08195，2026-05-05；PyTorch 原生端侧框架，从 MCU 到 SoC，可插拔后端、量化、profiling | E26 | P | 论文是设计描述，不代表所有后端性能 |
| F50 | llama.cpp Android 构建 | NDK：`ANDROID_ABI=arm64-v8a`、`ANDROID_PLATFORM=android-28`、`GGML_NATIVE=OFF`、`GGML_OPENMP=OFF`、`GGML_LLAMAFILE=OFF`、`LLAMA_OPENSSL=OFF`；Termux：`apt install git cmake libandroid-spawn` | E28 | A | Android 需 `LD_LIBRARY_PATH`；不要全局 `-march` |
| F51 | llama.cpp KleidiAI | `GGML_CPU_KLEIDIAI=ON` 仅 AArch64/arm64（含 Android arm64-v8a）；运行时自动选内核 | E27 | A | 不是强制使用；只对兼容 CPU 生效 |
| F52 | llama.cpp OpenCL/Adreno | `-DGGML_OPENCL=ON`；支持 Adreno 6xx/7xx/8xx、X1/X2、Snapdragon 8 Gen 3/8 Elite/8 Elite Gen 5、Dragonwing IQ-9075（Adreno 663）；OpenCL 2.0 需 `GGML_OPENCL_TARGET_VERSION=200`；MoE K-quant 在 6xx/7xx 回退 CPU；首次运行编译 kernel 较慢 | E29 | A | 建议 Q4_0/Q8_0/MXFP4 用于 Adreno MoE；基准丢弃首跑 |
| F53 | RKNN Model Zoo 示例 | 目录含 whisper、zipformer、PPOCR、wav2vec2、yamnet、YOLOv5–v11、yolo26、yolo_world、RetinaFace、MobileSAM、LPRNet、PPSEG、MMS-TTS 等 | E42 | A | 视觉/语音 NPU 模型的主来源 |
| F54 | sherpa-onnx | ASR/TTS/说话人/分离/VAD/语种/音频事件；Android/iOS/Windows/macOS/Linux/HarmonyOS；arm64/arm32/x64/riscv64；NPU：RKNN/QNN/Ascend/Axera/OpenVINO | E39 | A | 流式语音助手的首选前端 |
| F55 | whisper.cpp | 纯 C/C++；ARM NEON、Core ML、Vulkan、OpenVINO、Ascend NPU、Ryzen AI NPU；量化；`whisper-cli` | E40 | A | 需要 16-bit WAV；`whisper-stream` 示例为半秒采样 |
| F56 | jetson-containers | Jetson 的 CUDA 容器构建系统；包含 Ollama/vLLM 等容器（以仓库包列表为准） | E43 | A | vLLM 为社区构建，非 NVIDIA 官方 Jetson 支持 |
| F57 | RKLLM benchmark 方法 | RKLLM 2.0.0；64 输出；128 输入时上下文 320 / 2048 输入时 4096；预热后 3 次取中位；CPU/NPU 固定最高频；多模态仅文本输入、编码器另计 | E14 | A | 报告中的实测数字均来自此条件，不可直接等同业务场景 |
| F58 | RKLLM 支持缺口 | 支持列表未包含 Qwen3.6/3.8/4、MiniCPM5、LFM3；Qwen3.5 仅 benchmark 0.8B/2B/4B | E13/E14 | A | 9B/27B 未在 benchmark（U13） |
| F59 | RKLLM 运行时注意 | v1.x `.rkllm` 不能被 v2.0.0 加载；需重新转换并用新 `rkllm.h` 重编；部分平台缺 `libomp.so`；Python 3.10/3.11/3.12；Python 3.12 需 `BUILD_CUDA_EXT=0` | E13 | A | 部署前先统一工具链/运行时版本 |
| F60 | HailoRT GenAI / AI HAT+ 安装 | Hailo-10H 的 GenAI 提供 Ollama/OpenAI 兼容 REST API；Pi AI HAT+ 系列可用 `sudo apt install hailo-all` 安装运行时（以 Raspberry Pi AI HAT+ 文档为准） | E08/E10 | A\* | 官方页面 403；安装命令来自树莓派/Hailo 公开文档，**待按当前系统验证** |

---

## 5. 推导与估算（D01–D12）

| 编号 | 推导/估算 | 方法/公式 | 结果 | 依据 |
|---|---|---|---|---|
| D01 | 为什么 decode 看带宽 | 每 token 需读权重 `W_bytes`；Q4 权重每参数 0.5B → 2 FLOPs / 0.5 byte = 4 FLOP/byte；远低于设备脊点（Orin Nano 约 164 FLOP/byte） | decode 为 memory-bound | F01/F41，公式见报告 §1.4 |
| D02 | prefill 公式 | `t_prefill ≈ 2 × P_active × T / (η × F_peak)`；attention 随 T² 增长，长提示时占比上升 | 估算用 | 通用 Transformer 计算量 |
| D03 | Qwen3.5-4B KV cache | 8 个全注意力层 × 4 KV head × 256 head_dim × 2(K,V) × 2 字节 = 32KiB/token；4K ≈ 128MiB；32K ≈ 1GiB | 推算，需实测 | F31；混合 DeltaNet 层只保留固定状态 |
| D04 | Orin Nano Super 跑 Qwen3.5-4B | 102GB/s ÷ 2.55GB = 40 tok/s 理论；η=0.6–0.7 → 24–28；扣 KV/系统 → 18–28 | **估算，需实测** | F01/F41 |
| D05 | Pi 5 带宽与速度 | LPDDR4X-4267 按 32-bit 估算 ≈17GB/s；2B 14.3 理论 → 5–8；4B 6.7 → 2.5–4 | **估算，需实测** | F13/F41；34-bit/频率以 Pi 官方为准（U01） |
| D06 | 16GB 跑 MiniCPM5-15B-A2.5B | Q4 总权重 8.49GB；活跃 2.5B 约 1.5GB/token → 102GB/s ÷ 1.5 ≈ 68 tok/s 理论；η=0.5 → 25–40 | **估算，需实测** | F36/F41；MoE 路由/共享专家开销未计 |
| D07 | Thor 跑 Qwen3.5-27B | 273GB/s ÷ 15.59GB = 17.5 tok/s 理论；η=0.6 → 8–13 | **估算，需实测** | F05/F41 |
| D08 | Ryzen AI Max+ 395 跑 27B | 256GB/s ÷ 15.59GB = 16.4 tok/s 理论；η=0.6 → 8–13 | **估算，需实测** | F30（待核实）/F41 |
| D09 | TTS RTF | Piper/VITS 数十 M、Kokoro 82M；按 ARM CPU 实测经验范围 | Pi 5 Piper 0.05–0.2、Kokoro 0.4–1.0；RK3588 更低；Jetson 更低 | **工程估算**；见报告 §6.5；需实测 |
| D10 | 语音助手延迟 | VAD 20–30ms + ASR 0.3–1.0s + LLM 首 token 0.5–1.5s + TTS 首句 0.1–0.8s | 端到端首句 1.5–6s | **工程估算**；网络/温度/模型影响大 |
| D11 | 为什么 Gemma 4 E2B 占 3.12GB | 5.12B 总参数（含 embedding）；Q4 文件 3.12GB，比“2.3B effective”直观值大 | 文件实测 | F35/F41 |
| D12 | 人民币换算 | 1US$≈7.2¥，未核实当日汇率 | 用于预算档粗算 | **估算** |

---

## 6. 待核实清单（U01–U20）

| 编号 | 事项 | 现状 | 建议核实方式 |
|---|---|---|---|
| U01 | Raspberry Pi 5 官方规格/发布价 | 官网 403；价格来自渠道 E10/E11；发布价 8GB $80、16GB $120 未核实 | 查 Raspberry Pi 官方 datasheet/发布公告，或向代理索要报价 |
| U02 | AI HAT+ 2 官方规格 | 官网 403；8GB/40 TOPS/2.5W 由渠道 + Hailo 交叉 | 查 Raspberry Pi AI HAT+ 2 文档/数据手册 |
| U03 | Jetson AGX Thor 价格 | 发布价 $3,499；2026-12 商店页超时 | 查 NVIDIA 商店/代理实时报价 |
| U04 | Thor T5000/T4000 的 TOPS/内存对应 | 规格表抽取：T5000 128GB、T4000 64GB/1200 FP4 TFLOPS；需核对 | NVIDIA Jetson Thor datasheet |
| U05 | Orin NX 16GB/AGX Orin 32GB 的 2026 TOPS 口径 | 2026 页面 157/241；2025 资料 100/200 | 对照 NVIDIA datasheet 与 JetPack 版本说明 |
| U06 | RK1822 是否存在 | 未找到一级来源；仅见 RK1820/RK1828 | 向 Rockchip/代理确认型号与规格 |
| U07 | RK1820/RK1828 是否支持 RKLLM | RKLLM 2.0.0 平台列表无 RK1820；产品页写 RKNN | 查 RKLLM CHANGELOG/原厂 FAE |
| U08 | Orange Pi 6、Radxa Rock 5B+ 具体规格 | 官网页 404/未抓取 | 查官方 wiki/产品页 |
| U09 | Qualcomm RB3 Gen 2 / Rubik Pi 3 规格与价格 | 页面不完整；12 TOPS、$349/$199 为公开资料 | 查 Qualcomm 产品页/AI Hub 设备列表 |
| U10 | Synaptics Astra 型号/TOPS/价格 | 页面 404 | 查 Synaptics 官网型号页 |
| U11 | Intel N100/N150、AMD 395、Mac mini M4 Pro 规格/价格 | 页面 403/404 | 查 Intel ARK、AMD 产品页、Apple 商店 |
| U12 | Orin Nano Super 真实 tokens/s | 官方未给文本数值；本文为估算 | 按 F57 方法自测（llama.cpp/Ollama） |
| U13 | Qwen3.5-9B 的 RKLLM 转换/性能 | 支持列表写 Qwen3.5，但 benchmark 仅 0.8B/2B/4B | 用工具链实转，测精度/速度/内存 |
| U14 | Qwen4-35B-A3B 的 Q4 实际大小与运行平台 | 总参数 56.82B（HF）；Q4 约 30–32GB 为估算；LiteRT-LM 已支持 | 查 litert-community 模型卡/文件大小，并在 32/64GB 设备实测 |
| U15 | Qwen3-ASR/Qwen3.5 视频的端侧运行 | 无官方 RKNN/llama.cpp 路径；视频 token 成本未测 | 做 ONNX/QNN 转换；用 1–2fps 抽帧实测 |
| U16 | TTS RTF / 语音延迟 | 全部为工程估算 | 在 Pi 5/RK3588/Orin 上用同一文本、同一 ONNX 实测 |
| U17 | MediaPipe LLM Inference 弃用时间线 | 未取得官方公告 | 查 Google AI Edge 文档/发布说明 |
| U18 | 2026 价格与汇率 | 渠道价随行就市；汇率 7.2 为粗算 | 采购前询价；用当日汇率 |
| U19 | K230 的 NPU TOPS 与内存容量 | 官网首页未给 TOPS/内存；K230D 128MB 已确认 | 查 K230 datasheet |
| U20 | 所有命令/参数 | llama.cpp、RKLLM、LiteRT-LM、ExecuTorch、OpenVINO 均随版本变化 | 执行前看 `--help`/README，锁定版本 |

---

## 7. 关键数字的交叉核对

1. **“4B Q4 ≈ 2.5GB”**：Qwen3.5-4B Q4_K_M 文件实测 2.55GB（F41），与经验值 0.55GB/B 吻合；若按 4bit 纯权重算 4.66B×0.5B=2.33GB，差值是 embedding/lm_head 保留、量化元数据与对齐（F31/F41）。
2. **“8GB 能跑 9B Q4 吗”**：9B Q4 5.29GB + OS 1.4–1.8GB + 运行时 0.3–0.5GB + KV ≈ 7.2–7.6GB，理论可加载但几乎无余量，不能带视觉；报告将其归为“可尝试、不建议”（§3.2）。
3. **“16GB 能跑 27B Q4 吗”**：27B Q4 15.59GB + OS/KV 必然 >16GB；结论为“需要 24GB+”（§3.2、F41）。
4. **“Orin Nano 102GB/s 理论 30–40 tok/s”**：4B Q4 理论 40 tok/s，4B 实际预期 18–28（D04）；与 NVIDIA 官方“可跑至 8B”不矛盾（8B 是容量/能力，不是速度承诺，F02）。
5. **“Hailo-10H 40 TOPS 为何只有 9.45 tok/s”**：模型 1.2GB，带宽 17GB/s 理论上限约 14 tok/s，实测 9.45 已接近 67% 有效带宽（F09/D）；说明 decode 受带宽限制，TOPS 不是瓶颈。
6. **“RK3588 6 TOPS 为何比 Pi 5 快”**：RK3588 用 NPU（W4A8/W4A16）且有更高内存带宽；Pi 5 仅 CPU（约 17GB/s）（F16/F13）。RKLLM 4B 10.77 tok/s vs Pi 5 2.5–4（估算）。
7. **“Qwen4-35B-A3B 不是 35B”**：HF API 总参数 56.82B（F34），所以 Q4 约 30–32GB，不能按 35B×0.5=17.5GB 估算；这是本次调研发现的最重要口径陷阱之一。
8. **“Gemma 4 E2B 不是 2B”**：总参数 5.12B（F35），Q4 文件 3.12GB；按“2B”规划 8GB 设备会低估 1GB+ 内存。

---

## 8. 复核方法与命令

```powershell
# 1) 模型参数/许可证
Invoke-RestMethod "https://huggingface.co/api/models/Qwen/Qwen3.5-4B" |
  Select-Object id, createdAt, @{n='params';e={$_.safetensors.total}},
                @{n='license';e={$_.cardData.license}}, pipeline_tag

# 2) GGUF 文件大小
Invoke-RestMethod "https://huggingface.co/api/models/unsloth/Qwen3.5-4B-GGUF/tree/main" |
  Where-Object { $_.path -match '\.gguf$' } |
  Sort-Object size | ForEach-Object { "{0} {1:N2} GB" -f $_.path, ($_.size/1GB) }

# 3) 官方 benchmark
Invoke-WebRequest "https://raw.githubusercontent.com/airockchip/rknn-llm/main/benchmark.md" |
  Select-Object -ExpandProperty Content

# 4) 官方文档
Invoke-WebRequest "https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/build.md" |
  Select-Object -ExpandProperty Content
```

- 对未抓取到的页面（Raspberry Pi、Intel ARK、AMD、Qualcomm、Synaptics），报告中一律标“待核实”，未将其数值用于结论；渠道价格已标日期与来源。
- 对 2026 年 NVIDIA 规格页与 2025 年资料不一致的 TOPS，报告同时记录并提示以当前 datasheet 为准；没有用一个版本“覆盖”另一个版本。
- 对估计值（D 类），报告表格统一标注“估算，需实测”，不混入 F/M 类。

---

## 9. 结论中的事实对应关系

| 报告结论 | 支撑事实 |
|---|---|
| 第一约束是内存容量，第二是带宽 | F41/F42/F43、F01/F05/F13、F09/F10 |
| decode 看带宽、prefill 看算力 | D01/D02、F09/F10、F16（prefill 214 vs decode 10.77） |
| 8GB 以下 ≤4B 或专用小模型 | F41/F42、D04/D05、F35 |
| 16GB 可 8–9B Q4 或 2.5B 激活 MoE | F41/F42、F36、D06 |
| 27B 需要 24GB+ | F41、F42 |
| RKLLM 已支持 Qwen3.5（0.8B/2B/4B） | F15–F19 |
| Jetson Orin Nano 可跑至 8B（官方主张） | F02；实际速度 D04/U12 |
| Thor 128GB 可跑 122B-A10B Q4（估） | F05、F41、D07（估算） |
| Pi 5 CPU 只适合 ≤4B，4B 实时需 AI HAT+ 2/Orin | F13、F41、D05 |
| MCU 不能跑 0.5B+ LLM | F22、F24、F25、F41 |
