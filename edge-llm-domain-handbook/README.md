# 开源大模型领域化精简与 PC / 嵌入式端部署实战手册

> 版本：v1.4（2026-12-30）　|　范围：Qwen / DeepSeek 等开源大模型 → 领域数据 → SFT/蒸馏/压缩 → PC / 嵌入式部署 → 文本、语音、视觉/视频输入输出；新增 **Ubuntu 单用户可定制训练工作台** 与 **Kaggle 双 T4 + Cloudflare** 本地适配
> 读者：有 Python / Linux 基础、准备把开源模型做成“领域精简模型”并落到真实设备的工程师与项目负责人
> 说明：本手册外部来源访问日期以各文标注为准（主调研 2026-12-29，工作台竞品 2026-12-30）；价格、版本、吞吐等易变数据使用前请复核。训练/量化/真机部署命令来自官方文档与调研，当前环境无 GPU/开发板，**未实机训练/上板**；已实际运行验证的是原 18 项数据/蒸馏/评测/基准/语音视觉 Mock 测试，以及启动工程的 Advisor 22 项测试、WSL Ubuntu 环境体检、`core`+`advisor` 安装与 `smoke_test.sh`（见 `05-验证与记录/` 与启动工程 README）。

---

## 1. 从这里开始（按你的目标选入口）

| 你现在想做什么 | 先读这个 | 再动手 |
| --- | --- | --- |
| 30 分钟建立整体直觉 | `02-实战手册/00-手册总览与30分钟上手.md` | `03-示例工程/run_demo.ps1`、`tools/memory_calc.py` |
| 给项目选模型/算内存/定方案 | `01-调研资料/01-模型全景与选型.md`、`02-实战手册/01-需求定义与方案设计.md` | `04-模板与清单/01-项目立项与需求规格书.md` |
| 做领域数据/清洗/合成 | `02-实战手册/02-数据工程实战.md` | `03-示例工程/data/prepare_dataset.py` |
| 训练/微调 Qwen3.5 | `02-实战手册/03-领域适配训练实战.md` | `03-示例工程/train/` |
| 用 DeepSeek/Qwen 教师蒸馏 | `02-实战手册/04-蒸馏实战.md` | `03-示例工程/distill/` |
| 量化成 GGUF/NPU 格式 | `02-实战手册/05-量化与压缩实战.md` | `03-示例工程/quant/gguf_quantize.py` |
| 在 PC 上部署/提供 API | `02-实战手册/06-PC端部署实战.md` | `03-示例工程/deploy/llama_server.*`、`vllm_serve.sh` |
| 在 RK3588/Jetson/树莓派上部署 | `02-实战手册/07-嵌入式部署实战.md` | `01-调研资料/05-嵌入式与边缘部署.md` |
| 做语音输入输出 | `02-实战手册/08-语音交互实战.md` | `03-示例工程/deploy/voice_pipeline.py` |
| 做图像/OCR/视频理解 | `02-实战手册/09-视觉与视频实战.md` | `03-示例工程/deploy/vision_pipeline.py` |
| 做评测/验收/灰度 | `02-实战手册/10-评估与验收.md` | `03-示例工程/eval/`、`04-模板与清单/04-...` |
| 打包/OTA/合规/运维 | `02-实战手册/11-打包交付与OTA.md`、`12-安全合规与运维.md` | `04-模板与清单/05、06、09` |
| 排期/预算/团队 | `02-实战手册/13-项目模板与排期.md`、`01-调研资料/10-硬件与成本.md` | `04-模板与清单/01、10` |
| **做一个“需求→选型→数据→训练→端侧部署”的训练工作台** | `01-调研资料/11-端侧训练工作流平台竞品与方案.md`；**Ubuntu 单用户可定制版**：`01-调研资料/12-Ubuntu单用户可定制训练工作台方案.md`；**设计与操作**：`02-实战手册/14-Ubuntu单用户训练工作台设计与实施.md` | 启动工程 `03-示例工程/ubuntu-workbench/README.md`；模板 `04-模板与清单/11-端侧训练工作流需求与推荐模板.md` |
| **在 Kaggle 双 T4 上验证 + Cloudflare 发布** | `02-实战手册/15-Kaggle双T4开发与Cloudflare发布.md` | `03-示例工程/ubuntu-workbench/scripts/kaggle/`；`packs/manifests/train-kaggle.yaml` |

---

## 2. 核心结论（先看这 12 条）

1. **先选小模型 + 建金集，再决定要不要训练。** 2026 年底 Qwen3.5 的 0.8B/2B/4B/9B 是 Apache-2.0、原生图/视频输入、256K 上下文、支持工具调用与混合思考，很多场景轻量 SFT + 量化即可，不必重走预训练。
2. **DeepSeek 官方主力不适合端侧，但适合当教师。** DeepSeek-V4.1-Flash-1214 是 763B 级权重（552B 骨干、8B prefill 激活、1M 上下文、MIT），只能 API/多卡；端侧可用资产是 R1 蒸馏系列（1.5B–70B，MIT）与 DeepSeek-OCR-2（3.39B，Apache-2.0）。正确用法：Qwen3.5/Gemma 4 等做学生，DeepSeek V4.1-Flash/R1 做教师。
3. **端侧甜点：** 4GB→Qwen3.5-0.8B/专用小模型；8GB→Qwen3.5-4B Q4（约 2.5–2.9GB）；16GB→Qwen3.5-9B Q4/Q5、Gemma 4 12B、MiniCPM5-15B-A2.5B Q4（约 8.5GB）；24GB→Qwen3.5-27B Q4（约 15.6–16.7GB）或 35B-A3B Q4（约 20.5GB，紧）；48GB+→Qwen4-35B-A3B Q4（约 32–33GB）、35B-A3B Q8。**16GB 显存跑不了 27B Q4**（加 KV/mmproj 约 20.7GB）。
4. **MoE 内存按总参，速度按激活参数。** Qwen3.5-35B-A3B（35.95B 总/3B 激活）、MiniCPM5-15B-A2.5B（15B/2.5B）、Qwen4-35B-A3B（56.8B，含 20B n-gram embedding+2B MTP）。
5. **Qwen3.5 的混合注意力让 KV 小很多。** 4B/9B 约 32KiB/token（32K≈1GiB），27B 约 64KiB/token，35B-A3B 约 20KiB/token；Qwen3-VL 仍约 144KiB/token。运行时必须支持 `qwen35` 架构（llama.cpp 需 2026-02 之后版本；vLLM ≥0.17.0；MiniCPM5 需 llama.cpp ≥b12847、vLLM ≥0.35.0）。
6. **量化先 Q4_K_M，再按评测升 Q5/Q8。** Q4_K_M 不是通用最优；mmproj/视觉编码器保持 F16/Q8_0；官方 Qwen3.5-GPTQ-Int4 是部分量化（27B 文件约 28.16GB，接近 FP8）；KV 用 Q8_0，慎用 Q4_0。
7. **Qwen3.5 优先 bf16 LoRA，不默认 QLoRA。** Unsloth 明确不建议 Qwen3.5 的 4-bit QLoRA；显存参考：0.8B≈3GB、2B≈5GB、4B≈10GB、9B≈22GB、27B≈56GB、35B-A3B≈74GB；全参约为 LoRA 4 倍。
8. **蒸馏先做序列级/拒绝采样，GKD 是进阶。** DeepSeek V4.1-Flash 官方定价峰值 $0.30 输入/$1.20 输出每百万 tokens，非峰值减半（2026-12-29 官网）；100k 条×4k 输出约 $495（峰值）/约 $248（非峰值），不含重试/拒绝采样。同词表且有大显存再做 GKD。
9. **语音：流水线仍是默认，端到端是增强档。** 中文有 GPU 选 Qwen3-ASR-0.6B/1.7B（流式仅 vLLM）；CPU/嵌入式选 SenseVoice/Fun-ASR-Nano GGUF/Paraformer/whisper.cpp；CPU/ARM TTS 选 Kokoro/Piper；8GB 级端到端候选 LFM3-Omni-2B（注意许可）。
10. **视觉：OCR/文档优先专用小模型，再交给 VLM。** PaddleOCR-VL-1.6（0.959B）、MiniCPM-OCR-1.0（1.3B）、GLM-OCR（1.33B）、DeepSeek-OCR-2（3.39B）等；Qwen3.5-4B 在 8GB 是甜点。视觉 token 按 32×32 像素/token 计算，1024² 图约 1024 token、A4 300dpi 约 8580 token；视频 448²/2fps 在 224k token 预算下仅约 19 分钟。
11. **许可证分化，必须逐模型核对。** Apache-2.0：Qwen3.5/3.6/3.8-27B/Qwen4、Gemma 4 全系（已改 Apache-2.0）、MiniCPM、Granite 4.2、Qwen3-ASR/TTS 等；MIT：DeepSeek 全系/OCR/R1 蒸馏等；**Qwen3.8-Flash-Next 是 Qwen Community 1.0**（MAU/收入阈值、MaaS/AI 编程办公助手另授权）；**LFM3 年收入 ≥$10M 不在授权内**；Hunyuan 排除 EU/UK/KR 且不得用输出改进其他模型；Llama 3.2 有 7 亿 MAU 与命名要求；Qwen2.5-Omni-3B 为 qwen-research。
12. **自建端侧买的是隐私/离线/低延迟/数据主权，不必然是省钱。** 按 2026-12 官方 API 价，DeepSeek V4.1-Flash 峰值 $0.30/$1.20、非峰值减半；非峰值下自建在纯 token 上通常不如 API，峰值价 + 7×24 高利用率时部分设备（Orin Nano/Mac mini/4090/5090）可持平或更优；对 2.5 美元/百万 token 以上的高端 API，本地设备约 16%–29% 利用率即可 3 年回本。详细 TCO 与 2026 年内存涨价见 `01-调研资料/10-硬件与成本.md`（采购前按当日价重算）。

---

## 3. 目录结构

```
edge-llm-domain-handbook/
├─ README.md                         ← 你在这里
├─ 00-导航与索引/
│  ├─ 00-总目录.md                   全部文件清单与阅读顺序
│  ├─ 01-术语表.md
│  ├─ 02-学习路径与时间表.md
│  ├─ 03-决策树与速查卡.md
│  ├─ 04-常见问题FAQ.md
│  ├─ 05-来源总索引.md               所有 sources-* 的汇总
│  ├─ 06-更新日志.md
│  └─ 调研规范与共享背景.md
├─ 01-调研资料/                     12 份专题调研（模型/训练/压缩/PC/嵌入式/语音/视觉/合规/评测/硬件/工作流竞品/Ubuntu 工作台）
├─ 02-实战手册/                     16 章可照做的手册（00 总览 → 15 Kaggle 双 T4 + Cloudflare）
├─ 03-示例工程/                     可运行脚本、配置、样例数据、18 项测试，以及 ubuntu-workbench 启动工程
├─ 04-模板与清单/                   11 份模板/清单（立项、数据卡、模型卡、验收、上线/安全、实验记录、蒸馏提示词、Runbook、采购验收、工作流需求）
├─ 05-验证与记录/                   调研日志、事实核验表、脚本测试记录、覆盖度检查、工作台验证
└─ 06-来源存档/                     来源索引（sources-*.md）、HF 元数据快照、模型卡/config 快照
```

---

## 4. 30 分钟快速体验（不需要 GPU/网络）

```powershell
cd E:\AI_WORK\AI_DEV_LLM\edge-llm-domain-handbook\03-示例工程
python -m unittest discover -s tests -v     # 18 项测试，预期 OK
.\run_demo.ps1                              # Mock 服务 + 评测 + 基准 + 语音 + 视觉
python tools\memory_calc.py --list
python tools\memory_calc.py --model qwen3.5-4b --quant Q4_K_M Q8_0 --ctx 8192 32768 131072
python data\prepare_dataset.py --input samples\raw_domain.jsonl --out-dir samples\prepared --pii redact --near-dedup --emit both
```

---

## 5. Ubuntu 单用户训练工作台（新增）

目标：在 Ubuntu 单机上，单用户完成“需求 → base 模型/硬件推荐 → 依赖能力包 → 数据/训练 → 评测 → 端侧导出”，并保留深度定制/扩展能力。

**先读**：[`02-实战手册/14-Ubuntu单用户训练工作台设计与实施.md`](02-实战手册/14-Ubuntu单用户训练工作台设计与实施.md)（设计 + 逐步操作）。

**启动工程**：[`03-示例工程/ubuntu-workbench/README.md`](03-示例工程/ubuntu-workbench/README.md)

- Advisor：需求→模型/硬件/依赖推荐（19 模型、17 任务、10 许可证；规则 + 版本化 KB）；
- Packs：`core/advisor/train-cuda/train-kaggle/train-client/infer-*/eval/export-gguf/edge-*` 能力包；默认 dry-run；
- Ubuntu 脚本：体检、基础依赖、TrainBench 安装/启动、Advisor 启动、冒烟测试、systemd 单元；
- 当前验证：Advisor 22 项单测在 Windows 与 WSL Ubuntu 24.04 均通过；WSL 上 `core`+`advisor` 安装、`/health`、`/api/recommend`、`smoke_test.sh`（5 通过 0 失败）通过；Kaggle 上 2×T4 检查、core/advisor/train-kaggle 安装、Advisor 8765 与 TrainBench 3000 启动已跑通；**GPU 训练/GGUF 导出/Cloudflare 隧道/边缘转换未验证**。

```bash
cd ~/edge-workbench/ubuntu-workbench
bash scripts/check_ubuntu.sh
bash scripts/install_prereqs.sh
python3 packs/packctl.py plan --packs core,advisor,train-cuda
python3 packs/packctl.py install --packs core,advisor --execute --yes
bash scripts/start_advisor.sh
```

---

## 6. 资料与验证说明

- **调研过程**：见 `05-验证与记录/01-调研过程日志.md`；事实核验见 `05-验证与记录/facts-*.md`；来源索引见 `06-来源存档/sources-*.md` 与 `00-导航与索引/05-来源总索引.md`。
- **脚本验证**：`05-验证与记录/03-脚本测试记录.md`；最近一次 `unittest` 结果见 `05-验证与记录/unittest-output.txt`。
- **覆盖度检查**：`05-验证与记录/04-覆盖度检查表.md`；引用抽查见 `05-验证与记录/05-来源与引用抽查记录.md`。
- **未验证边界**：无 GPU/开发板环境，训练、GGUF 转换/量化、真机部署命令未在本机执行；已在各章明确标注，需按目标硬件复测。
- **工作台验证**：Advisor 规则/接口/知识库、packctl 计划、`core`+`advisor` 安装、WSL 冒烟测试、Kaggle 2×T4 检查与 Advisor/TrainBench 启动已验证；GPU 训练、GGUF 导出、Cloudflare 隧道、systemd 实际启动、Docker 构建、RKLLM/Jetson/LiteRT 真机转换仍未验证，见 `02-实战手册/14-...` §10、`15-...` 与启动工程 README。
- **纠错/更新**：在 `05-验证与记录/` 记录问题与证据，更新对应章节与 `00-导航与索引/06-更新日志.md`。

---

## 7. 一句话行动建议

> 今天先用 `03-示例工程` 跑通闭环、用 `memory_calc.py` 算清目标设备内存；本周用 Qwen3.5-4B 在 8GB/16GB 设备上跑出零样本基线；只有当基线差距可量化且数据/教师预算明确时，才进入 SFT → 蒸馏 → 量化 → 真机验收。不要先训练，再想部署。
