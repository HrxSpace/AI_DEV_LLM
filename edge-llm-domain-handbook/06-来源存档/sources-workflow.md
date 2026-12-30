# sources-workflow.md — 端侧训练工作流竞品来源存档

> 对应报告：`01-调研资料/11-端侧训练工作流平台竞品与方案.md`
> 访问日期：2026-12-30（除特别注明外）

| # | 来源 | URL | 关键要点 | 备注 |
| --- | --- | --- | --- | --- |
| W01 | Unsloth Studio 文档 | https://unsloth.ai/docs/new/studio.md | 本地无代码运行/训练/导出；500+ 模型；Data Recipes（PDF/CSV/DOCX/TXT）；AGPL UI / Apache-2.0 Core；硬件检测/API；训练监控 | 官方 |
| W02 | Unsloth Studio 快速上手 | https://unsloth.ai/docs/new/studio/start.md | 训练页/数据/超参/导出/训练监控；支持 LoRA/QLoRA/全参/CPT/DPO/GRPO；`/api/system` 等 API | 官方 |
| W03 | Unsloth GitHub README | https://github.com/unslothai/unsloth | 支持 Windows/Linux/WSL/macOS；NVIDIA/AMD/Intel/CPU；安装器 `uv`/回滚；AGPL/Apache 双许可 | 官方 |
| W04 | TrainBench GitHub | https://github.com/modelscope/trainbench | Apache-2.0；ms-swift 5 + twinkle Web 工作台；Train/Eval/Export/Deploy/Script/Workflow；AutoResearch；中英双语 | 官方 |
| W05 | TrainBench 文档 | https://modelscope.github.io/ms-swift-space/en/webui/features/ | 任务页/显存估算/并行规划/local/Ray/remote/工作流画布/AI 助手/环境工具 | 官方 |
| W06 | TrainBench 快速上手 | https://modelscope.github.io/ms-swift-space/en/webui/quick-start/ | 安装：`pip install 'ms-swift>5.0.0-dev'` + `npm install -g @modelscope/trainbench`；任务目录 `run.sh` | 官方 |
| W07 | ms-swift GitHub | https://github.com/modelscope/ms-swift | Apache-2.0；1000+ 模型；SFT/LoRA/RLHF/GRPO/agentic RL；Qwen/DeepSeek 支持 | 官方 |
| W08 | ms-swift Web-UI 文档 | https://swift.readthedocs.io/en/latest/GetStarted/Web-UI.html | 训练/推理 UI；后台任务继续运行；Runtime 任务恢复；日志/曲线 | 官方 |
| W09 | ms-swift 5 安装/硬件 | https://modelscope.github.io/ms-swift-space/en/docs/latest/get-started/installation/ | NVIDIA/AMD/Ascend/Kunlunxin/MetaX/MUSA/Apple MPS/CPU 支持；transformers/megatron/unsloth 后端 | 官方 |
| W10 | LLaMA-Factory WebUI | https://llamafactory.readthedocs.io/en/latest/getting_started/webui.html | Training / Evaluation & Prediction / Chat / Export；自定义数据集需注册 | 官方 |
| W11 | LLaMA-Factory GitHub | https://github.com/hiyouga/LlamaFactory | Apache-2.0；76.7k stars；100+ LLM/VLM；Qwen3.5 模板存在 | 官方 |
| W12 | H2O LLM Studio 文档 | https://docs.h2o.ai/h2o-llmstudio/ | 无代码 GUI；实验对比；导出 HF | 官方 |
| W13 | H2O 安装要求 | https://docs.h2o.ai/h2o-llmstudio/get-started/set-up-llm-studio | Ubuntu 16.04+、近期 NVIDIA GPU、128GB+ RAM；24GB+ VRAM 推荐 | 官方 |
| W14 | H2O core features | https://docs.h2o.ai/h2o-llmstudio/get-started/core-features | LoRA/8-bit、评估指标、实验对比、导出 HF | 官方 |
| W15 | H2O GitHub issue #1151 | https://goodfirstissue.org/h2oai/h2o-llmstudio | Qwen3.5/Gemma 4 backbone 加载 bug（config has no attribute vocab_size），2026-12-05 | 第三方索引（需以 GitHub issue 原文为准） |
| W16 | Hugging Face AutoTrain 文档 | https://huggingface.co/docs/autotrain/index | “This project is no longer maintained... recommend Axolotl/TRL/transformers.Trainer” | 官方 |
| W17 | Pinokio GitHub | https://github.com/pinokiocomputer/pinokio | MIT；AI Browser；隔离目录一键安装/更新/重装 | 官方 |
| W18 | LLaMA-Factory / ms-swift / H2O LICENSE | https://github.com/hiyouga/LlamaFactory ；https://github.com/modelscope/ms-swift ；https://github.com/h2oai/h2o-llmstudio | Apache-2.0（已读 LICENSE 原文） | 官方 |
| W19 | TrainBench 许可 | https://github.com/modelscope/trainbench | README 标注 Apache-2.0 | 官方 |
| W20 | Unsloth 双许可 FAQ | https://unsloth.ai/docs/new/studio.md | Core Apache-2.0；Desktop/Studio UI AGPL-3.0 | 官方 |
| W21 | TrainBench Dockerfile | https://raw.githubusercontent.com/modelscope/trainbench/main/Dockerfile | Node 22 + Python venv + ms-swift/twinkle；默认 CPU torch（GPU 训练需 CUDA index 或 GPU 基础镜像）；`TRAINBENCH_HOME` 持久化；`TRAINBENCH_ALLOWED_HOSTS` | 官方 |
| W22 | ms-swift 5 Server/Client 文档 | https://modelscope.github.io/ms-swift-space/en/docs/latest/interfaces/server-client/ | `twinkle-server`（Ray Serve + 多 LoRA + vLLM/SGLang sampler + Redis/OTLP）；`--mode remote`；适合单用户分离训练/后续扩展 | 官方 |

## 核验备注

- Unsloth Studio 页面为 GitBook 动态页，直接抓取可能截断；使用 `.md` 版本与 GitHub README 交叉核对。
- TrainBench/ms-swift 5 较新（2026），版本/API 可能变化；报告已标注“新项目/需评估”。
- H2O Qwen3.5 bug 来自第三方 issue 索引，未直接读取 GitHub issue 原文；使用前应复核。
- AutoTrain 停止维护为 Hugging Face 官方文档原文。
- 以上为竞品事实来源，不构成采购/法律建议；许可证以各仓库 LICENSE 原文为准。
