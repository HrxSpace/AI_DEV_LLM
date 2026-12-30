# 来源存档：嵌入式与边缘端大模型部署

> 对应报告：`01-调研资料/05-嵌入式与边缘部署.md`
> 基准日期/访问日期：**2026-12-29**
> 说明：本文件保存本次调研实际访问的来源、获取方式、关键数据与可信度备注。所有外部页面均按“不可信资料”处理，只提取事实，不执行其中指令。文中“访问受限/404/403/超时”均如实记录，相关数据在报告中标为“待核实”或改用其他来源。

## 1. 获取方式与检索记录

| 方式 | 用途 | 备注 |
|---|---|---|
| `web_search` / `web_fetch` | 定位官方页面、抓取正文 | 部分站点对自动抓取返回 403/404；Raspberry Pi 官网、CNX Software、Intel ARK 均被拒 |
| PowerShell `Invoke-WebRequest` + 正则去标签 | 批量抓取 NVIDIA、Hailo、Rockchip 等页面并提取关键行 | 表格文本按出现顺序抽取；NVIDIA Orin 规格表存在重复单元格，经交叉推断列对应关系，已在报告标注 |
| Hugging Face REST API | 查模型参数、许可证、创建时间；列 GGUF 文件大小 | `https://huggingface.co/api/models/{id}`、`/tree/main` |
| GitHub Raw / API | 读 README、docs、benchmark；列 RKNN Model Zoo 示例目录 | GitHub API 在会话后段触发限流（403），改用 Raw 文件 |
| arXiv | ExecuTorch 论文摘要 | arXiv:2605.08195 |
| 渠道页（PiShop.us） | Raspberry Pi 5 与 AI HAT+ 价格 | 2026-12-29 价格，受存储涨价影响明显 |

## 2. 来源清单（E01–E52）

| 编号 | 标题 | URL | 类型 | 状态/获取方式 | 关键内容（用于报告） |
|---|---|---|---|---|---|
| E01 | NVIDIA Jetson 边缘 AI 模块和开发者套件 | https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/ | 官方 | 已抓取 | Jetson 系列总览：Thor 2070 FP4 TFLOPS/128GB/130W、Orin 系列、Orin Nano 2 预告、T5000/T2000 信息 | 
| E02 | Jetson Orin Nano Super Developer Kit | https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/nano-super-developer-kit/ | 官方 | 已抓取 | 67 INT8 TOPS、6×A78AE 1.7GHz、8GB 128-bit LPDDR5 102GB/s、7/15/25W、1024 CUDA+32 Tensor |
| E03 | NVIDIA 技术博客：Jetson Orin Nano Developer Kit Gets a “Super” Boost（2024-12-17） | https://developer.nvidia.com/blog/nvidia-jetson-orin-nano-developer-kit-gets-a-super-boost/ | 官方博客 | 已抓取 | $249（原 $499）、1.7×、67 sparse TOPS、可跑至 8B（Llama-3.1-8B）、生命周期至 2032、JetPack 6.1 开 MAXN |
| E04 | NVIDIA Jetson Orin 系列规格页 | https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/ | 官方 | 已抓取 | Orin NX 16GB 157 TOPS/102.4GB/s/10–25W、NX 8GB 117 TOPS、AGX Orin 32GB 241 TOPS、64GB 275 TOPS/204.8GB/s、Industrial 248 TOPS |
| E05 | NVIDIA Jetson Thor 产品页 | https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-thor/ | 官方 | 已抓取 | AGX Thor DK：2070 FP4 TFLOPS（稀疏）、2560 CUDA、128GB 256-bit LPDDR5X 273GB/s、14×Neoverse-V3AE、40–130W、1TB NVMe；T5000/T4000 模组 128/64GB、T4000 1200 TFLOPS、40–70W |
| E06 | NVIDIA JetPack SDK | https://developer.nvidia.com/embedded/jetpack | 官方 | 已抓取 | JetPack 7 支持 Orin+Thor、Linux 6.8、Ubuntu 24.04；JetPack 7.2 支持 Yocto；Thor 用 SBSA/CUDA 13 |
| E07 | Hailo-10H AI Accelerator | https://hailo.ai/products/ai-accelerators/hailo-10h-ai-accelerator/ | 官方 | 已抓取 | 40 TOPS INT4 / 20 TOPS INT8、2.5W 典型、LPDDR4/4X、工业 -40~85℃、车规 -40~105℃、支持 TF/TFLite/Keras/PyTorch/ONNX、主机 x86/ARM、OS Linux/Windows/Android |
| E08 | Hailo 博客：Bringing Generative AI to the Edge: LLM on Hailo-10H | https://hailo.ai/blog/bringing-generative-ai-to-the-edge-llm-on-hailo-10h/ | 官方博客 | 已抓取 | Qwen2-1.5B-Instruct：TTFT 289ms/96 输入 token、TPS 9.45、KV 2048、内存 1.2GB、4bit 静态对称权重；HailoRT GenAI 提供 Ollama/OpenAI 兼容 REST API |
| E09 | Hailo 博客：Evaluating Edge AI Processor in the Generative AI Era | https://hailo.ai/blog/evaluating-edge-ai-processor-in-the-generative-ai-era/ | 官方博客 | 已抓取 | 带宽墙：1B 模型 4bit 在 17GB/s LPDDR4X 上最高约 40 tok/s，4B 需 4 倍带宽；decode 受内存带宽主导，视频/图像 prefill 更吃算力 |
| E10 | PiShop.us：Raspberry Pi AI HAT+ 2 | https://www.pishop.us/product/raspberry-pi-ai-hat-2/ | 渠道 | 已抓取 | AI HAT+ 2 $200、Hailo-10H、40 TOPS INT4、8GB 板载 RAM、视觉性能约等于 26 TOPS AI HAT+；相关商品 AI HAT+ 26 TOPS $119.95、13 TOPS $76.95 |
| E11 | PiShop.us：Raspberry Pi 5 16GB / 8GB | https://www.pishop.us/product/raspberry-pi-5-16gb/ | 渠道 | 已抓取 | 16GB $385、8GB $175（2026-12-29）；LPDDR4X-4267；BCM2712 4×A76 2.4GHz、VideoCore VII |
| E12 | Raspberry Pi AI HAT+ 2 官方产品页 | https://www.raspberrypi.com/products/ai-hat-plus-2/ | 官方 | **403，未取得正文** | 规格/价格改用 E10/E07 交叉 |
| E13 | airockchip/rknn-llm README（RKLLM） | https://github.com/airockchip/rknn-llm | 官方 | 已抓取 | RKLLM 2.0.0；平台 RK3588/3576/3562/RV1126B；模型列表含 Qwen2/2.5/3/3.5、Gemma2/3/3n/4、Qwen3-VL、MiniCPM-V-2.6、DeepSeek-OCR、LFM2.5-VL-450M 等；v1.x `.rkllm` 与 v2.0.0 不兼容；新增 W4A8/W4A16/混合量化、OpenAI 兼容 server、流式 prefill |
| E14 | RKLLM benchmark.md | https://github.com/airockchip/rknn-llm/blob/main/benchmark.md | 官方 | 已抓取 | RK3588/RK3576/RK3562/RV1126B 文本与多模态实测；Qwen3.5-4B W4A8 214.46/10.77 tok/s、2783MiB；2B 345.13/21.57；0.8B 677.32/41.93；Gemma4-E2B 344.13/17.76；多模态 Qwen3.5-0.8B 编码 690ms、prefill 754、decode 31.51 |
| E15 | 飞凌嵌入式 RK1820/RK1828 M.2 算力卡 | https://www.forlinx.com/product/rk1828-217.html | 代理商/厂商 | 已抓取 | 20 TOPS INT8、RK1820 内置 2.5GB / RK1828 5GB 3D 堆叠 DRAM、M.2 M-Key 2280、适配 RK3568/RK3576/RK3588/RK3572、支持 INT4/INT8/INT16/FP8/FP16/BF16、厂商称 3B–7B LLM/VLM、RKNN 生态；价格未标 |
| E16 | Radxa Fogwise AIRbox Q900 | https://radxa.com/products/fogwise/airbox-q900 | 官方 | 已抓取 | Dragonwing IQ-9075、8×Kryo Gen6 2.36GHz、Adreno 663、双 Hexagon NPU 合计 200 TOPS（厂商口径）、36GB LPDDR5 6400 + ECC、128GB UFS 3.1、104×84×45mm |
| E17 | ST STM32N6 系列 | https://www.st.com/en/microcontrollers-microprocessors/stm32n6-series.html | 官方 | 已抓取 | Cortex-M55 800MHz（Helium）、Neural-ART 1GHz 最高 600 GOPS、N6x7 4.2MB 连续 SRAM、ISP/相机接口 |
| E18 | Waveshare Wiki：RDK X5 | https://waveshare.com/wiki/RDK-X5 | 二手 | 已抓取 | Sunrise 5、10 TOPS、8×Cortex-A55、4GB/8GB、1G-bit NAND/TF |
| E19 | Espressif ESP32-P4 | https://www.espressif.com/en/products/socs/esp32-p4 | 官方 | 已抓取 | 双核 RISC-V 最高 400MHz、AI 指令扩展、768KB SRAM + 8KB TCM、可选 PSRAM、LP 核 40MHz |
| E20 | Espressif ESP32-S3 | https://www.espressif.com/en/products/socs/esp32-s3 | 官方 | 已抓取 | 双核 Xtensa LX7 240MHz、512KB SRAM、向量指令（ESP-DSP/ESP-NN/ESP-WHO/ESP-Skainet） |
| E21 | Milk-V Jupiter | https://milkv.io/jupiter | 官方 | 已抓取 | SpacemiT K1/M1、8×X60 RISC-V（RVA22/RVV1.0）、2.0 TOPS（CPU 向量融合）、4/8/16GB LPDDR4X |
| E22 | NVIDIA/TensorRT-LLM README | https://github.com/NVIDIA/TensorRT-LLM | 官方 | 已抓取 | 2024-11-26 公告：Jetson AGX Orin 初始支持，JetPack 6.1，v0.12.0-jetson 分支 |
| E23 | NVIDIA/TensorRT-Edge-LLM README | https://github.com/NVIDIA/TensorRT-Edge-LLM | 官方 | 已抓取 | C++ 边缘 LLM/VLM/ASR/动作模型运行时；Jetson/DRIVE/DGX Spark；0.12.1（2026-12）支持 Qwen4-35B-A3B、LFM3-1.7B；0.11/0.12 支持 Qwen3.8-27B、Gemma4 全家、Qwen3-Omni；trtedge CLI、OpenAI 兼容 server |
| E24 | google-ai-edge/LiteRT-LM README | https://github.com/google-ai-edge/LiteRT-LM | 官方 | 已抓取 | v0.21.0；平台 Android/iOS/Web/Desktop/IoT（Raspberry Pi）；Gemma 4 全家、Qwen4-35B-A3B、EmbeddingGemma；`.litertlm`；GPU/NPU；CLI 示例；Gemma4-E4B MTP 在 Raspberry Pi 上跑 |
| E25 | pytorch/executorch README | https://github.com/pytorch/executorch | 官方 | 已抓取 | `.pte`；XNNPACK、Core ML、Qualcomm、MediaTek、Cortex-M、Arduino 等；LLM 支持（量化、长上下文、工具调用、投机解码、OpenAI 兼容 server） |
| E26 | ExecuTorch 论文（arXiv:2605.08195） | https://arxiv.org/abs/2605.08195 | 论文 | 已抓取 | 2026-05-05 提交；PyTorch 原生端侧部署、统一导出、可插拔后端、从 MCU 到 SoC、量化与 profiling |
| E27 | llama.cpp docs/build.md | https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md | 官方 | 已抓取 | CMake、`GGML_NATIVE=OFF`、KleidiAI（AArch64/Android arm64-v8a）、Vulkan、OpenCL、Android NDK 构建选项 |
| E28 | llama.cpp docs/android.md | https://github.com/ggml-org/llama.cpp/blob/master/docs/android.md | 官方 | 已抓取 | Android Studio、Termux（`apt install git cmake libandroid-spawn`）、NDK 交叉编译（`ANDROID_ABI=arm64-v8a`、`ANDROID_PLATFORM=android-28`、`GGML_NATIVE=OFF`、`LLAMA_OPENSSL=OFF`） |
| E29 | llama.cpp docs/backend/OPENCL.md | https://github.com/ggml-org/llama.cpp/blob/master/docs/backend/OPENCL.md | 官方 | 已抓取 | OpenCL 面向 Adreno；支持 Adreno 6xx/7xx/8xx、X1/X2、Snapdragon 8 Gen 3/8 Elite/8 Elite Gen 5、Dragonwing IQ-9075/Adreno 663；`-DGGML_OPENCL=ON`；OpenCL 2.0 需 `GGML_OPENCL_TARGET_VERSION=200`；MoE K-quant 回退规则；首次运行慢 |
| E30 | Qwen/Qwen3.5-4B 模型卡 | https://huggingface.co/Qwen/Qwen3.5-4B | 官方 | 已抓取 | 4B、32 层、hidden 2560、8×(3×Gated DeltaNet→FFN + 1×Gated Attention→FFN)、GQA 4 KV head/head_dim 256、视觉编码器、上下文 262,144 原生、可扩至 1,010,000、Apache-2.0 |
| E31 | Hugging Face API：Qwen3.5 / Qwen3 / Qwen3.6 / Qwen3.8 / Qwen4 各尺寸 | https://huggingface.co/api/models/Qwen/Qwen3.5-4B | 官方元数据 | API 查询 | 参数：Qwen3.5 0.8B 0.873B、2B 2.274B、4B 4.660B、9B 9.653B、27B 27.781B、35B-A3B 35.952B；Qwen3-1.7B 2.032B、Qwen3-4B 4.022B、Qwen3-8B 8.191B；Qwen3.6-27B/Qwen3.8-27B 27.781B；**Qwen4-35B-A3B 56.823B**（名称 35B 与总参数不符）；均为 apache-2.0 |
| E32 | google/gemma-4-E2B-it 模型卡 | https://huggingface.co/google/gemma-4-E2B-it | 官方 | 已抓取 | E2B：2.3B effective（5.1B with embeddings）；E4B：4.5B effective（8B with embeddings）；128K 上下文（小模型）；文本/图像/音频；QAT；Apache-2.0；E2B BF16 5.12B |
| E33 | Hugging Face API：google/gemma-4-E4B-it | https://huggingface.co/api/models/google/gemma-4-E4B-it | 官方元数据 | API 查询 | E4B 总参数 7.996B、Apache-2.0、any-to-any；E2B 总参数 5.123B |
| E34 | openbmb/MiniCPM5-15B-A2.5B 模型卡 | https://huggingface.co/openbmb/MiniCPM5-15B-A2.5B | 官方 | 已抓取 | 15.0B 稀疏 MoE、16 experts/token、2.5B 激活（名称）、面向端侧 agent、Apache-2.0、有 GGUF/LiteRT/MLX |
| E35 | openbmb/MiniCPM-V-4.7-1B 模型卡 | https://huggingface.co/openbmb/MiniCPM-V-4.7-1B | 官方 | 已抓取 | 1B 版本、单图/多图/视频、On-Device、Rockchip/Houmo/Intel/AMD/Arm day-0、GGUF/BNB/AWQ、llama.cpp/Ollama、Apache-2.0 |
| E36 | LiquidAI/LFM3-1.7B 模型卡 | https://huggingface.co/LiquidAI/LFM3-1.7B | 官方 | 已抓取 | 1.73B、256K 上下文、4bit 约 1GB、面向 edge、LFM Open License v1.0、llama.cpp/Ollama/LM Studio |
| E37 | Qwen/Qwen3-ASR-0.6B 模型卡 | https://huggingface.co/Qwen/Qwen3-ASR-0.6B | 官方 | 已抓取 | 0.6B/1.7B 两档；52 语言/方言（30 语言 + 22 中文方言）；流式/离线统一；Apache-2.0；0.94B 参数 |
| E38 | hexgrad/Kokoro-82M 模型卡 | https://huggingface.co/hexgrad/Kokoro-82M | 官方 | 已抓取 | 82M 参数 TTS、Apache-2.0、轻量 |
| E39 | k2-fsa/sherpa-onnx README | https://github.com/k2-fsa/sherpa-onnx | 官方 | 已抓取 | ASR/TTS/说话人/分离/VAD/语种/音频事件；Android/iOS/Windows/macOS/Linux/HarmonyOS；arm64/arm32/x64/riscv64；NPU：RKNN/QNN/Ascend/Axera/OpenVINO |
| E40 | ggml-org/whisper.cpp README | https://github.com/ggml-org/whisper.cpp | 官方 | 已抓取 | 纯 C/C++；ARM NEON、Core ML、Vulkan、OpenVINO、Ascend NPU、Ryzen AI NPU；量化；`whisper-cli` |
| E41 | Hugging Face GGUF 文件树（多仓库） | https://huggingface.co/unsloth/Qwen3.5-4B-GGUF | 官方元数据 | API 查询 | Qwen3.5 0.8B/2B/4B/9B/27B/35B-A3B 的 Q4_K_M/Q8_0 大小；Qwen3-1.7B/4B/8B；MiniCPM5-15B-A2.5B 8.49/14.87GB；MiniCPM-V-4.7-1B 0.63/1.01GB + mmproj 1.03GB；LFM3-1.7B 1.02/1.72GB、VL-2B、Omni-2B；Gemma4 E2B q4_0 3.12GB、E4B q4_0 4.80GB + mmproj 0.92GB；Granite 4.2 3B 2.09/3.63GB；Qwen3.6-27B 15.66/26.63GB；Qwen3.8-27B 15.43/27.05GB |
| E42 | airockchip/rknn_model_zoo examples | https://github.com/airockchip/rknn_model_zoo | 官方 | 已抓取（GitHub API 列目录） | 示例：whisper、zipformer、PPOCR、wav2vec2、yamnet、YOLOv5–v11、yolo26、yolo_world、RetinaFace、MobileSAM、LPRNet、PPSEG、MMS-TTS 等 |
| E43 | dusty-nv/jetson-containers | https://github.com/dusty-nv/jetson-containers | 官方 | 已抓取 README | 面向 Jetson 的 CUDA 容器构建系统；Ollama/vLLM 等容器（具体包以仓库为准） |
| E44 | NVIDIA 开发者论坛：TensorRT-LLM for Jetson | https://forums.developer.nvidia.com/t/tensorrt-llm-for-jetson/313227 | 官方论坛 | 已抓取 | 2024-11-13 发布；TensorRT-LLM 面向 Jetson AGX Orin；JetPack 6.1、v0.12.0-jetson 分支 |
| E45 | Raspberry Pi AI HAT+ 官方产品页 | https://www.raspberrypi.com/products/ai-hat-plus/ | 官方 | **403，未取得正文** | 规格/价格改用 E10 |
| E46 | Qualcomm RB3 Gen 2 开发者套件 | https://www.qualcomm.com/developer/hardware/rb3-gen-2-development-kit | 官方 | **抓取不完整（仅骨架）** | QCS6490/12 TOPS/价格未在本次取得一级正文；报告标“待核实” |
| E47 | Radxa Rock 5B+ 文档 | https://docs.radxa.com/en/rock5/rock5b | 官方 | **404/未取得正文** | 报告按 RK3588 平台归类，具体配置待核实 |
| E48 | AMD Ryzen AI Max+ 395 产品页 | https://www.amd.com/en/products/processors/laptop/ryzen/ai-max-series/amd-ryzen-ai-max-plus-395.html | 官方 | **404，未取得正文** | 报告 128GB/256GB/s/50 TOPS 为公开资料整理，待核实 |
| E49 | Intel N100 规格页 | https://www.intel.com/content/www/us/en/products/sku/231803/intel-n100-processor-6m-cache-up-to-3-40-ghz/specifications.html | 官方 | **403，未取得正文** | 报告 N100/N150 规格为公开资料整理，待核实 |
| E50 | Axera Chips Explained: AX630C, AX8850, AX8860 | https://jared.lynskey.co.nz/en/posts/2026/axera-chips-ax630c-ax8850-ax8860 | 二手 | 已抓取（搜索摘要） | AX630C 3.2 TOPS、2×A53 1.2GHz；AX650N 发布时 10.8 TOPS、现称 18 TOPS、8×A55；AX620A 3.6 TOPS |
| E51 | Kendryte 开发者社区官网 | https://www.kendryte.com/ | 官方 | 已抓取（JS 渲染，首页文本） | K230/K230D AI SoC；K230D 集成 128MB LPDDR4；K230 为 RISC-V AIoT SoC（K230 具体内存容量未在首页确认，报告标“典型 1GB，待核实”） |
| E52 | Synaptics Astra 产品页 | https://www.synaptics.com/products/embedded-processors/astra | 官方 | **404，未取得正文** | 报告仅列名称与“待核实”，未采用具体 TOPS/价格 |

## 3. 抓取失败/受限来源汇总

| 编号 | URL | 症状 | 处理 |
|---|---|---|---|
| E12 | raspberrypi.com/products/ai-hat-plus-2/ | 403 Forbidden（web_fetch 与 PowerShell 均失败；web_fetch 提示可用 Parallel 回退，但本会话未获用户授权） | 用 E10（PiShop）与 E07（Hailo）交叉；价格标“渠道价” |
| E45 | raspberrypi.com/products/ai-hat-plus/ | 403 | 用 E10 的 AI HAT+ 13/26 价格 |
| E46 | qualcomm.com/developer/hardware/rb3-gen-2-development-kit | 只返回空骨架，无规格 | 相关单元格标“待核实” |
| E47 | docs.radxa.com/en/rock5/rock5b | 404（产品页 /products/rock5/5bplus/ 也 404） | 不采用其具体规格，按 RK3588 平台归类 |
| E48 | amd.com/.../amd-ryzen-ai-max-plus-395.html | 404 | 标“待核实” |
| E49 | intel.com/.../n100 | 403 | 标“待核实” |
| E52 | synaptics.com/products/embedded-processors/astra | 404 | 仅列名，不采用具体参数 |
| — | cnx-software.com、thepihut.com | 403/429 | 未使用；改用 PiShop |
| — | marketplace.nvidia.com/robotics-edge、nvidianews（Thor 价格） | 超时/无价格文本 | Jetson Thor 价格标“发布价，待复核” |

## 4. 数据提取细节（便于复核）

### 4.1 Hugging Face 元数据

查询命令示例：

```powershell
Invoke-RestMethod "https://huggingface.co/api/models/Qwen/Qwen3.5-4B" |
  Select-Object id, createdAt, @{n='params';e={$_.safetensors.total}},
                @{n='license';e={$_.cardData.license}}, pipeline_tag
```

结果（2026-12-29）：

| 模型 | 参数量 | 许可证 | 创建日期 | pipeline |
|---|---:|---|---|---|
| Qwen3.5-0.8B | 873,438,784 | apache-2.0 | 2026-02-28 | image-text-to-text |
| Qwen3.5-2B | 2,274,069,824 | apache-2.0 | 2026-02-28 | image-text-to-text |
| Qwen3.5-4B | 4,659,865,088 | apache-2.0 | 2026-02-27 | image-text-to-text |
| Qwen3.5-9B | 9,653,104,368 | apache-2.0 | 2026-02-27 | image-text-to-text |
| Qwen3.5-27B | 27,781,427,952 | apache-2.0 | 2026-02-24 | image-text-to-text |
| Qwen3.5-35B-A3B | 35,951,822,704 | apache-2.0 | 2026-02-24 | image-text-to-text |
| Gemma 4 E2B-it | 5,123,178,051 | apache-2.0 | 2026-03-02 | any-to-any |
| Gemma 4 E4B-it | 7,996,156,490 | apache-2.0 | 2026-03-02 | any-to-any |
| MiniCPM5-15B-A2.5B | 15,002,556,640 | apache-2.0 | 2026-11-18 | text-generation |
| MiniCPM-V-4.7-1B | 1,554,476,272 | apache-2.0 | 2026-10-06 | image-text-to-text |
| LFM3-1.7B | 1,728,801,536 | other (lfm1.0) | 2026-10-23 | text-generation |
| LFM3-VL-2B | 1,918,181,888 | other | 2026-10-19 | image-text-to-text |
| LFM3-Audio-2B | 2,002,332,928 | other | 2026-09-08 | any-to-any |
| LFM3-Omni-2B | 2,166,928,384 | other | 2026-10-21 | any-to-any |
| Qwen3-ASR-0.6B | 938,008,576 | apache-2.0 | 2026-01-28 | automatic-speech-recognition |
| Qwen3-ASR-1.7B | 2,349,217,408 | apache-2.0 | 2026-01-28 | automatic-speech-recognition |
| Granite 4.2-3B | 3,659,737,600 | apache-2.0 | 2026-08-07 | text-generation |
| Qwen3-1.7B | 2,031,739,904 | apache-2.0 | — | text-generation |
| Qwen3-4B | 4,022,468,096 | apache-2.0 | — | text-generation |
| Qwen3-8B | 8,190,735,360 | apache-2.0 | — | text-generation |
| Qwen3.6-27B | 27,781,427,952 | apache-2.0 | 2026-04 | text-generation |
| Qwen3.8-27B | 27,781,427,952 | apache-2.0 | 2026-08 | text-generation |
| **Qwen4-35B-A3B** | **56,823,261,843** | apache-2.0 | 2026-12-03 | image-text-to-text |

> Qwen4-35B-A3B 的 config：256 个 expert、每 token 8 个、40 层、hidden 2048、1M 最大位置、视觉编码器；名称中的“35B”不等于总参数。Qwen3-1.7B 的实际参数为 2.03B（不是 1.7B）。

### 4.2 GGUF 文件大小（节选）

- `unsloth/Qwen3.5-4B-GGUF`：Q4_K_M 2.55GB、Q8_0 4.17GB、mmproj-F16 0.63GB。
- `unsloth/Qwen3.5-9B-GGUF`：Q4_K_M 5.29GB、Q8_0 8.87GB、mmproj-F16 0.86GB。
- `unsloth/Qwen3.5-27B-GGUF`：Q4_K_M 15.59GB、Q8_0 26.63GB、mmproj-F16 0.86GB。
- `unsloth/Qwen3.5-35B-A3B-GGUF`：Q4_K_M 20.50GB、Q8_0 34.37GB、mmproj-F16 0.84GB。
- `openbmb/MiniCPM5-15B-A2.5B-GGUF`：Q4_K_M 8.49GB、Q8_0 14.87GB。
- `openbmb/MiniCPM-V-4.7-1B-gguf`：Q4_K_M 0.63GB、Q8_0 1.01GB、mmproj 1.03GB/0.84GB。
- `LiquidAI/LFM3-1.7B-GGUF`：Q4_K_M 1.02GB、Q8_0 1.72GB。
- `google/gemma-4-E2B-it-qat-q4_0-gguf`：3.12GB + mmproj 0.92GB；`gemma-4-E4B-it-qat-q4_0-gguf`：4.80GB + mmproj 0.92GB。
- `ibm-granite/granite-4.2-3b-GGUF`：Q4_K_M 2.09GB、Q8_0 3.63GB。
- `Qwen/Qwen3-4B-GGUF`：Q4_K_M 2.33GB、Q8_0 3.99GB；`unsloth/Qwen3-1.7B-GGUF`：Q4_K_M 1.03GB、Q8_0 1.71GB；`unsloth/Qwen3-8B-GGUF`：Q4_K_M 4.68GB、Q8_0 8.11GB。

### 4.3 关键官方实测（RKLLM，原文条件）

- 测试版本 RKLLM 2.0.0；生成 64 token；128 输入时上下文上限 320，2048 输入时 4096；预热后测 3 次取中位；CPU/NPU 固定最高频率；多模态仅文本输入、视觉编码器另计。
- RK3588 Qwen3.5-4B W4A8：prefill 214.46 tok/s、decode 10.77 tok/s、峰值 2782.96MiB。
- RK3588 Qwen3.5-4B W8A8：prefill 217.59、decode 6.61、峰值 4480.25MiB。
- RK3588 Qwen3.5-2B W4A16：prefill 345.13、decode 21.57、峰值 1509.45MiB。
- RK3588 Qwen3.5-0.8B W4A8：prefill 677.32、decode 41.93、峰值 793.96MiB。
- RK3576 Qwen3.5-0.8B W4A16：prefill 286.44、decode 24.15、峰值 674.23MiB。
- RK3576 Gemma4-E2B W4A16：prefill 138.60、decode 9.59、峰值 1472.23MiB。
- RK3562 Qwen3.5-0.8B W8A8：prefill 131.86、decode 8.56、峰值 997.53MiB。
- RK3588 多模态 Qwen3.5-0.8B：图像编码 690ms（448×448）、prefill 754.01 tok/s、decode 31.51 tok/s；RK3576：815ms、261.76、23.91。

### 4.4 NVIDIA Jetson 规格表的口径问题

- E04 的 HTML 表格在去标签后出现“9 列但 8 个 AI 性能值/5 个 GPU 值”的现象，推测同一数值的相邻列被合并。结合 GPU 核数（2048/1792/1024/512）与内存（64/64/64+ECC/32/16/8/8/8/4GB）推断列顺序为：AGX Orin DK 275、AGX Orin 64GB 275、Industrial 248、32GB 241、Orin NX 16GB 157、NX 8GB 117、Nano Super 67、Nano 8GB 34、Nano 4GB 20（部分值可能被省略）。
- 报告只采用可确认的系列上限与带宽：AGX Orin 系列最高 275 TOPS、Orin NX 系列最高 157 TOPS、Orin Nano 67 TOPS；具体到 2026 页面上的 241/157 等数值，报告已注明“2026 规格页；2025 年资料为 200/100 TOPS”，采购以当前 datasheet 为准。

## 5. 引用规范

- 报告正文使用 `[E##]` 编号引用；本文件编号与报告“参考来源”表一一对应。
- 来源优先级：官方页面/模型卡/GitHub/论文 > 官方博客 > 渠道/二手。渠道价格仅用于 2026-12-29 时点参考，不代表长期价格。
- 所有估算值在报告中以“估算，需实测”标注；本文件不重复列估算，详见 `05-验证与记录/facts-edge.md`。
