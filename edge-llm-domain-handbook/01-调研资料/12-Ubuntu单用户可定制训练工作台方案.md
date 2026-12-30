# Ubuntu 单用户可定制端侧训练工作台方案

> 基准日期：2026-12-30　|　前提：部署在 Ubuntu（单机/单用户），不做多用户/RBAC/多租户；强调**自主定制、可扩展、许可证自主**；允许基于成熟开源项目改造加速。
> 结论：**以 TrainBench（Apache-2.0）+ ms-swift 5（Apache-2.0）为基座，增加“需求→模型/硬件推荐 + 依赖能力包 + 边缘导出”三个自研模块；Unsloth Studio 仅作参考/可选独立工具，不作为改造基座；LLaMA-Factory 作为第二训练后端/备选。**

---

## 0. 为什么这个场景下选 TrainBench + ms-swift

你的约束是：**Ubuntu + 单用户 + 可深度定制/扩展 + 许可证自主 + 可改造现成项目加速**。据此重新评估：

| 候选 | Ubuntu 单用户 | 可定制/可扩展 | 许可证自主 | 工作流完整度 | 结论 |
| --- | --- | --- | --- | --- | --- |
| **TrainBench + ms-swift 5** | ✅ Linux/Ubuntu，本地 GPU、Ray、远程训练 | ✅ React 18 + Node/Python 双栈；Apache-2.0；插件/技能/组件/工作流画布；`run.sh` 可脱离 UI 重放 | ✅ Apache-2.0（README/LICENSE 需 fork 前再核对） | ✅ 训练/评测/导出/部署/脚本/工作流/AutoResearch/显存估算 | **首选基座** |
| LLaMA-Factory WebUI | ✅ Ubuntu，成熟 | ⚠️ Apache-2.0，但 Gradio 表单 UI 定制成本较高 | ✅ Apache-2.0 | ⚠️ 训练/评测/对话/导出；无工作流/Agent/远程训练 | **第二后端/备选基座** |
| Unsloth Studio | ✅ Ubuntu 可运行 | ❌ UI 为 AGPL-3.0；桌面/本地导向；难做深度产品化改造 | ⚠️ 自用可，闭源分发/服务受限 | ⚠️ 数据配方/训练/导出强；无需求/硬件规划、无边缘 NPU | **只作参考或独立工具**；Core Apache-2.0 可作加速后端 |
| H2O LLM Studio | ⚠️ 需 Ubuntu + NVIDIA + 128GB RAM | ⚠️ Apache-2.0，但 Qwen3.5 支持有 bug | ✅ | ⚠️ 无代码训练/实验对比；无端侧/工作流 | 不推荐 |
| AutoTrain | — | — | — | **已停止维护** | 不选 |
| 自研薄层 + LLaMA-Factory/ms-swift | ✅ | ✅ 最高 | ✅ | 需自己补工作流/评测/导出 | **如果 TrainBench 不稳定，选它** |

**关键判断：**
- TrainBench 已经帮你解决了“训练/评测/导出/部署/工作流/显存估算/本地与远程执行/中文界面”的 60–70%，且是 Apache-2.0，适合二次开发。
- 它缺少的正是你的差异化：**需求→base/硬件推荐、依赖能力包、边缘部署**；这三块以“独立插件/独立服务”方式加上去，既保留上游升级能力，又形成自己的核心资产。
- Unsloth Studio 虽然本地体验最好，但 UI 是 AGPL-3.0，且没有硬件规划/边缘部署；作为单用户自用工具很好，但作为“可长期自主定制”的基座不如 Apache-2.0 的 TrainBench/LLaMA-Factory。

---

## 1. 单用户 Ubuntu 架构（简化版）

```
┌──────────────────────────── Ubuntu 单机 / 单用户 ────────────────────────────┐
│ 浏览器 (http://127.0.0.1:7860 或局域网)                                      │
│   │                                                                          │
│   ├─ TrainBench Web UI（React 18 + Vite/Node 22；Apache-2.0）               │
│   │    ├─ 原生页：Train / Evaluate / Export / Deploy / Script / Workflow     │
│   │    ├─ 原生能力：显存估算/并行规划、AutoResearch、AI 助手、任务日志       │
│   │    └─ 自研页（插件式扩展）：需求向导 / 推荐与硬件评估 / 依赖与下载 / 边缘导出 │
│   │                                                                          │
│   ├─ 自研 Advisor 服务（FastAPI，可选独立进程）                              │
│   │    ├─ 需求解析（规则+可选 LLM）                                           │
│   │    ├─ 模型/硬件知识库（YAML/JSON，版本化）                                │
│   │    ├─ 容量/性能/成本估算（复用 memory_calc 公式）                         │
│   │    └─ 许可证过滤/推荐解释                                                 │
│   │                                                                          │
│   ├─ 依赖能力包管理器（uv / Docker image / 离线包）                           │
│   │    ├─ 探测本机 GPU/驱动/磁盘 → 生成依赖计划 → 预检 → 安装/回滚            │
│   │    └─ 能力包：core / infer-cuda / train-cuda / eval / export-gguf / edge-* │
│   │                                                                          │
│   └─ ms-swift 5 + twinkle（Apache-2.0；训练/评测/部署/远程训练）              │
│        ├─ local（本机 GPU） / ray（本机多卡或集群） / remote（twinkle-server） │
│        ├─ Qwen3.5/3.6/3.8/4、DeepSeek、Gemma 4 等训练/评测/导出              │
│        └─ llama.cpp / Ollama / vLLM 导出与本地运行                            │
│                                                                              │
│  存储：本地文件系统（SQLite 可选）+ 模型/数据/checkpoint/报告目录；无多租户  │
└──────────────────────────────────────────────────────────────────────────────┘
```

**单用户简化点：**
- 不需要 RBAC/SSO/多租户/配额/审计系统；最多保留单用户密码/Token 和操作日志。
- 不需要 PostgreSQL/Redis（TrainBench 文件状态 + SQLite 足够；只有用 `twinkle-server` 远程训练时才需要 Redis 持久化）。
- 不需要 Kubernetes；用 **Docker Compose** 或 **systemd + 本机 venv** 即可；后续需要多机再上 Ray。
- 不需要复杂消息队列；任务用子进程/`run.sh` + 日志/SSE；TrainBench 已自带任务管理。
- 目标目录结构简单：`~/trainbench/`（工作区）+ `~/models/`（模型缓存）+ `~/datasets/` + `~/outputs/` + `~/edge-packs/`。

---

## 2. 基座怎么落地（Ubuntu）

### 2.1 方案 A：直接用 TrainBench 官方镜像/源码（最快验证）
- TrainBench 仓库自带 `Dockerfile`（Node 22 + Python venv + ms-swift + twinkle），默认 `TORCH_INDEX_URL` 是 CPU；**本机 GPU 训练需要把 PyTorch 换成 CUDA 构建**，或使用 ms-swift 的 CUDA 镜像作为基础镜像再安装 Node/TrainBench。
- 官方安装（本机环境）：
  ```bash
  # Ubuntu 22.04/24.04；先装 NVIDIA 驱动、CUDA、uv、Node.js 18+
  pip install uv
  uv pip install 'ms-swift>5.0.0-dev' --torch-backend=auto
  npm install -g @modelscope/trainbench
  trainbench
  ```
- 运行后浏览器打开终端打印的地址；任务状态在 `~/.trainbench` 或 `TRAINBENCH_HOME`；每个任务目录有 `run.sh`，可脱离 UI 重放。
- 远程/分离训练：`twinkle-server` + `twinkle-client`，支持多 LoRA 共享同一基座、Ray Serve、vLLM/SGLang sampler、Redis 持久化；单用户可选，不是必须。
- 注意：ms-swift 5 / TrainBench 较新（2026），建议先锁定 commit/版本、做一次完整回归，再决定是否长期 fork。

### 2.2 方案 B：Fork TrainBench（推荐的产品化路径）
```bash
git clone https://github.com/modelscope/trainbench.git
cd trainbench/webui
npm ci
npm run dev
```
- 前端：React 18 + Vite + TypeScript；后端：Node/Vite 中间件（任务执行器、模型配置、OpenAI 代理）；训练子进程调用 ms-swift。
- 你的自研模块放在**独立目录/独立服务**（`advisor/`、`packs/`、`edge-export/`），通过 REST/CLI 与 TrainBench 交互；不要直接大改上游核心文件，降低同步成本。
- 定制入口：
  - 前端加“需求向导/推荐/依赖/边缘导出”页面与菜单；
  - 后端加 `/api/advisor/*`、`/api/packs/*`、`/api/edge/*` 路由（或独立 FastAPI 服务，由 Nginx/Traefik 反代到同域）；
  - 训练仍走 ms-swift/`run.sh`；导出走 `swift export` + llama.cpp；评测走 `swift eval`/evalscope + 你的金集脚本。
- 许可：TrainBench/ms-swift 均为 Apache-2.0；保留 LICENSE/NOTICE，标注修改；模型/数据集许可另行跟踪。

### 2.3 方案 C：自研薄层 + LLaMA-Factory/ms-swift（如果 TrainBench 不适合）
- 前端 Next.js/React；后端 FastAPI + SQLite；任务用子进程 + SSE；
- 训练后端 LLaMA-Factory 或 ms-swift；导出 llama.cpp；
- 优点：完全自主、无上游 UI 耦合；缺点：工作流/评测/Agent/日志/对比都要自己补，MVP 约 3–4 周，产品化 2–3 个月。
- 适合：TrainBench 的架构/质量/维护性经 2 周评估后不满足要求，或你希望 UI/数据模型完全自主。

### 2.4 不选 Unsloth Studio 作为基座的原因
- UI AGPL-3.0：单用户自用没问题，但如果未来要分发/做成对外服务/闭源产品，义务会变重；而 TrainBench/LLaMA-Factory 是 Apache-2.0，更适合“自主定制 + 未来可能产品化”。
- 桌面/本地导向：没有 TrainBench 的任务生命周期/工作流/远程训练/AutoResearch/显存并行规划。
- 没有需求→硬件推荐/依赖能力包/边缘 NPU 部署。
- 但 **Unsloth Core（Apache-2.0）** 可作为训练加速后端（尤其 Qwen3.5 bf16 LoRA）；**Unsloth Studio** 可作为你个人日常快速训练/对比的独立工具，不影响主平台。

---

## 3. 自研的三个核心模块（保持“薄”）

### 3.1 需求→模型/硬件推荐器（Advisor）
- 输入：领域/任务/模态/数据量/训练机/目标设备/延迟/离线/预算/许可证/用户水平。
- 流程：硬过滤（许可证/模态/内存/运行时）→ 能力打分 → 容量/性能/成本估算 → Top 3 + 理由/风险 + 手动覆盖。
- 输出：base 模型、训练方法（LoRA/CPT/蒸馏）、训练机建议、目标设备配置、量化、依赖计划、下一步。
- 实现：FastAPI + YAML/JSON 知识库 + `memory_calc.py` 公式；LLM 只做自然语言解析与解释，推荐由确定性规则完成。
- 数据来源：本手册 `01-调研资料/`、HF 元数据、官方模型卡、你的真机 benchmark（持续校准）。
- 模板：`04-模板与清单/11-端侧训练工作流需求与推荐模板.md`。

### 3.2 依赖能力包管理器（Packs）
- 单用户也不需要“全局 pip 乱装”；按能力包安装，避免 CUDA/PyTorch/transformers 冲突。
- 能力包：`core`、`infer-cuda`、`train-cuda`、`eval`、`export-gguf`、`edge-rknn`/`edge-jetson`/`edge-litert`（后续）。
- 实现：每包一个 manifest（平台/GPU/CUDA/Python/包版本/大小/哈希/许可证/烟雾测试）；`uv` 独立 venv 或 Docker 镜像；预检→安装→测试→写锁文件；失败回滚；支持离线 wheelhouse/镜像。
- 单用户简化：不需要多用户隔离，但仍建议“每项目一个 venv/容器”，避免污染主环境；可共享模型缓存。
- 参考：Unsloth 安装器（`uv`、`--torch-backend=auto`、回滚）、Pinokio（隔离目录/重装）、ms-swift Docker 镜像。

### 3.3 端侧导出/部署（Edge Export）
- 第一阶段（MVP）：合并 LoRA → GGUF（Q4_K_M/Q5_K_M/Q8_0）→ llama.cpp/Ollama 启动脚本 + 模型卡/SHA256；复用 `gguf_quantize.py`。
- 第二阶段：目标设备 profile（8GB 迷你主机、16GB 显卡、RK3588/RK3576、Jetson、Pi 5）；生成对应运行时命令/内存/延迟预期/已知坑。
- 第三阶段：RKLLM/RKNN、TensorRT Edge-LLM、LiteRT-LM/ExecuTorch 转换脚本与能力包。
- 目标：从“训练完成”到“目标设备可运行”不超过 1 小时（GGUF 路径）。

---

## 4. 自主定制/扩展的机制设计

| 层级 | 扩展点 | 做法 |
| --- | --- | --- |
| UI | 新页面/菜单/表单 | Fork TrainBench 前端（React），新页面放独立路由；或独立 Next.js 前端 + 反代 |
| 业务 API | 推荐/依赖/边缘 | 独立 FastAPI 服务，REST/JSON；与 TrainBench 同域反代；不侵入上游核心 |
| 训练后端 | 新模型/新算法/新框架 | ms-swift 插件/`--external_plugins`、自定义训练脚本、TrainBench `Script` 任务、`run.sh` |
| 数据 | 清洗/合成/格式 | 自定义 Python 数据脚本（TrainBench Script/Workflow 节点）；复用本手册数据脚本 |
| 评测 | 新指标/金集/裁判 | 自定义 eval 脚本 + ms-swift eval/evalscope；输出统一报告 |
| 导出/部署 | 新量化/新硬件 | `export-gguf`/自定义导出脚本；后续 RKLLM/Jetson/LiteRT 适配器 |
| 工作流 | 新流水线 | TrainBench Workflow 画布 + 自定义节点（Apache-2.0 源码可改） |
| 知识库 | 新模型/硬件/基准 | `models.yaml`/`hardware.yaml`/`benchmarks.yaml`/`licenses.yaml`，版本化；热更新 |
| 训练引擎 | 加速/替代 | 适配器：ms-swift（默认）、LLaMA-Factory、Unsloth Core；接口统一 `plan/validate/run/export` |

**原则：**
- 自研代码尽量以**独立包/独立服务/插件**形式存在，少改上游核心；方便 `git rebase` 跟上游同步。
- 所有配置/任务/产物落盘为可读文件（YAML/JSON/SQLite/`run.sh`），可脱离 UI 复现；避免黑盒。
- 为未来可能的“多用户/团队”保留 API 边界（现在不做 RBAC，但接口按资源/项目建模，后续可加）。
- 许可证：保留 Apache-2.0 LICENSE/NOTICE；不要引入 AGPL 代码到闭源分发路径；模型/数据/教师条款单独登记。

---

## 5. 单用户 Ubuntu 部署建议

### 5.1 机器配置
- 单机 GPU 工作站：Ubuntu 22.04/24.04；NVIDIA 驱动 + CUDA；1 张 24GB 显卡（4090/3090/5090 等）可覆盖 4B–27B LoRA/量化；16GB 卡可 4B–9B；无 GPU 可用远程/云训练（TrainBench remote）。
- 系统盘 NVMe 100GB+；数据盘 1–4TB（模型/数据/checkpoint/量化产物）；内存 32–64GB。
- 可选：Docker + NVIDIA Container Toolkit（推荐，隔离依赖）；若不用 Docker，用 `uv` 独立 venv + systemd。

### 5.2 部署形态（推荐顺序）
1. **Docker Compose（推荐）**：`trainbench`（GPU 版镜像）+ 可选 `advisor` + 可选 `ollama/llama.cpp`；模型/数据卷挂载；端口只绑定 127.0.0.1 或局域网 + 反向代理。
2. **本机 venv + systemd**：`uv` 装 ms-swift/TrainBench；`systemd` 守护；适合不想用 Docker 的单机。
3. **分离训练服务**（可选）：`twinkle-server`（Ray Serve + GPU） + TrainBench/客户端；单用户也能把训练与 UI 分离，便于升级/重启 UI 不影响任务。
4. 不建议一上来上 K8s；单用户/单机 Docker Compose 足够，后续需要多机再加 Ray。

### 5.3 端口/访问/安全
- 默认只监听 `127.0.0.1`；需要局域网访问再开 `0.0.0.0` + 反向代理 + 密码/Token；TrainBench 官方也提示不要直接暴露到不可信网络。
- 单用户密码/Token 足够；不需要 SSO/RBAC；保留操作日志与模型/数据版本。
- 模型/数据/教师 API Key 用环境变量或密钥文件，不入库/不入日志。

---

## 6. 实施路线（单用户版）

| 阶段 | 时间 | 目标 | 交付 |
| --- | --- | --- | --- |
| 0. 验证 | 3–5 天 | Ubuntu GPU 上跑通 TrainBench + ms-swift：Qwen3.5-4B LoRA → eval → export GGUF → llama.cpp 推理 | 验证报告、版本锁定清单、问题清单 |
| 1. 推荐器 | 1–2 周 | 需求向导 + Top-3 推荐 + 硬件估算（复用模板/公式） | Advisor 服务/页面、模型/硬件知识库 v0.1 |
| 2. 依赖包 | 1–2 周 | `core`/`train-cuda`/`infer-cuda`/`export-gguf` 能力包 + 预检/安装/回滚 | 能力包 manifest、安装脚本、锁文件 |
| 3. 数据/训练闭环 | 1–2 周 | 数据上传/校验 → TrainBench 训练 → 评测 → GGUF 导出 | 端到端演示、报告模板 |
| 4. 边缘导出 | 2–3 周 | 目标设备 profile + GGUF/Ollama/llama.cpp 启动包；后续 RKLLM/Jetson | 边缘包、设备测试记录 |
| 5. 扩展/优化 | 持续 | 插件 SDK、LLaMA-Factory/Unsloth Core 适配、自定义评测/奖励/工作流 | 扩展文档、示例插件 |

**先做哪一个？** 先做 0（3–5 天验证）→ 再做 1（推荐器）→ 再做 2（依赖包）→ 3（数据/训练闭环）。不要先做边缘 RKNN，等 GGUF 路径跑通后再加。

---

## 7. 决策检查点（2 周后）

- TrainBench 的代码质量/升级频率/与 ms-swift 5 的耦合度是否可接受？
- 本机 GPU 训练是否稳定（Qwen3.5-4B/9B LoRA、显存/速度/导出）？
- 依赖安装是否可复现（Docker vs uv）？
- 推荐器的输出是否被你自己/同事认可？
- 如果 TrainBench 不满足：切换到“自研薄层（Next.js/FastAPI）+ ms-swift/LLaMA-Factory”，保留 Advisor/Packs/Edge 三个模块（它们本来就是独立服务，迁移成本低）。

---

## 8. 最终建议

1. **基座**：Fork **TrainBench（Apache-2.0）** + **ms-swift 5（Apache-2.0）**；Ubuntu 单机 Docker Compose 起步；LLaMA-Factory 作为第二后端；Unsloth Core 作为可选加速；Unsloth Studio 只作独立参考工具（AGPL，不做基座）。
2. **自研**：Advisor（需求→模型/硬件推荐）、Packs（依赖能力包）、Edge Export（GGUF/端侧）三个独立模块；尽量少改上游核心。
3. **自主权**：Apache-2.0 基座 + 独立模块 + 配置文件/`run.sh` 可复现；模型/数据/教师许可单独登记；不引入 AGPL 到闭源产品路径。
4. **范围**：单用户/单机/单 GPU 优先；不做多用户/RBAC/K8s；保留 API/项目边界，未来需要时再扩展。
5. **第一周就做**：Ubuntu GPU 上 `TrainBench + ms-swift` 跑通 Qwen3.5-4B LoRA → eval → GGUF → llama.cpp；同时用模板做一次人工推荐，确认 Advisor 的字段/规则。

> 相关：`01-调研资料/11-端侧训练工作流平台竞品与方案.md`（竞品与通用产品方案）、`04-模板与清单/11-端侧训练工作流需求与推荐模板.md`（字段/推荐/能力包模板）、`01-调研资料/04-PC端部署.md`、`05-嵌入式与边缘部署.md`。
