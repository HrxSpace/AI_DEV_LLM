# facts-workflow.md — 端侧训练工作流竞品事实核验

> 对应报告：`01-调研资料/11-端侧训练工作流平台竞品与方案.md`；日期：2026-12-30。

| # | 事实 | 来源 | 级别 | 备注 |
| --- | --- | --- | --- | --- |
| 1 | Unsloth Studio 是本地无代码 UI，支持运行/训练/导出 500+ 模型 | W01/W02/W03 | 官方 | 支持 Qwen4/DeepSeek-V4.1/Gemma4 等 |
| 2 | Unsloth Studio 支持 Windows/Linux/WSL/macOS；NVIDIA/AMD/Intel/CPU | W03 | 官方 | 多 GPU 支持 |
| 3 | Unsloth Core 为 Apache-2.0；Studio/Desktop UI 为 AGPL-3.0 | W03/W20 | 官方 | 闭源商业产品勿直接 fork UI |
| 4 | Unsloth Studio 有 Data Recipes（PDF/CSV/DOCX/TXT→数据集） | W01 | 官方 | 图节点工作流，NeMo Data Designer 驱动 |
| 5 | Unsloth Studio 安装器自动处理 Python/PyTorch/依赖，支持 rollback | W03 | 官方 | `uv`、`--torch-backend=auto`、`UNSLOTH_NO_TORCH=1` |
| 6 | Unsloth Studio 没有需求→模型/硬件采购推荐，也没有 RKLLM/Jetson/LiteRT 边缘部署 | W01/W02 | 观察/推断 | 官方文档功能范围内未见；属产品缺口判断 |
| 7 | TrainBench 是 ms-swift 5 + twinkle 的 Web 工作台，Apache-2.0 | W04 | 官方 | 2026 年较新项目 |
| 8 | TrainBench 覆盖 Train/Eval/Export/Deploy/Script/Workflow，支持 local/Ray/remote | W04/W05/W06 | 官方 | 含显存估算/并行规划/AutoResearch/AI 助手 |
| 9 | TrainBench 安装需 `ms-swift>5.0.0-dev` + `npm install -g @modelscope/trainbench` | W06 | 官方 | 需同一 Python 环境有 ms-swift |
| 10 | ms-swift 为 Apache-2.0；支持 NVIDIA/AMD/Ascend/昆仑芯/MetaX/MUSA/Apple MPS/CPU | W07/W09 | 官方 | Qwen3.5/3.6/3.8/4、DeepSeek-V4 最佳实践 |
| 11 | LLaMA-Factory 为 Apache-2.0，WebUI 四页（Training/Eval/Chat/Export） | W10/W11 | 官方 | 自定义数据集需在 data_info.json 注册 |
| 12 | H2O LLM Studio 为 Apache-2.0；安装要求 Ubuntu 16.04+、NVIDIA GPU、128GB+ RAM | W13 | 官方 | 24GB+ VRAM 推荐用于较大模型 |
| 13 | H2O 对 Qwen3.5/Gemma 4 backbone 有已知加载 bug（issue #1151） | W15 | 第三方 | 使用前复核 GitHub issue |
| 14 | Hugging Face AutoTrain 已停止维护 | W16 | 官方 | 推荐改用 Axolotl/TRL/transformers.Trainer |
| 15 | Pinokio 为 MIT；AI Browser，隔离目录一键安装/运行 AI 应用 | W17 | 官方 | 不是训练工作流 |
| 16 | 没有单一开源项目完整覆盖“需求→base/硬件推荐→数据→训练→评测→端侧部署+依赖选择” | 以上综合 | 分析判断 | 基于 2026-12-30 功能范围；市场会变化 |
| 17 | TrainBench Dockerfile 默认安装 CPU 版 torch；本地 GPU 训练需换 CUDA 构建或使用 GPU 基础镜像 | W21 | 官方 | 构建参数 `TORCH_INDEX_URL`、`INSTALL_SWIFT`、`TRAINBENCH_HOME` |
| 18 | ms-swift 5 提供 `twinkle-server`/`twinkle-client` 与 `swift --mode remote`；支持 Ray Serve、多 LoRA、vLLM/SGLang sampler、Redis 持久化 | W22 | 官方 | 单用户可选，不是必须；生产需 Redis/API key/TLS |

## 待核实

- Unsloth Studio 在 AMD/Intel NPU 上的训练支持程度（AMD 2026-11 宣布 NPU 支持，需确认是推理还是训练）。
- TrainBench/ms-swift 5 的稳定版本发布时间、生产案例与社区规模（目前较新）。
- H2O issue #1151 最新状态与修复版本。
- Unsloth Studio 是否计划加入“需求/硬件规划/边缘部署”功能（持续关注）。
- 各项目许可证/商业条款的最新变化。
