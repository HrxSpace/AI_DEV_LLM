# 14 · Ubuntu 单用户训练工作台设计与实施

> 目标：在 **Ubuntu 单机、单用户** 环境里，把“需求输入 → base 模型/硬件推荐 → 依赖能力包 → 数据/训练 → 评测 → 端侧导出”做成可定制、可扩展、可复现的工作台。
> 基座：**TrainBench（Apache-2.0）+ ms-swift 5（Apache-2.0）**；自研薄层：**Advisor（推荐器）**、**Packs（依赖能力包）**、**Edge Export（端侧导出）**。
> 配套启动工程：[`ubuntu-workbench`](../03-示例工程/ubuntu-workbench/README.md)（Advisor 可运行、Packs 可预检、Ubuntu 脚本与 systemd 单元）。
> 基准日期：2026-12-30。版本、价格、许可证为快照，落地前复核；本文不构成法律意见。

---

## 0. 先看结论（TL;DR）

1. **不要造训练引擎。** 训练/评测/导出/部署用 ms-swift 5，Web 工作台用 TrainBench（Apache-2.0），必要时把 LLaMA-Factory 作为第二训练后端；Unsloth Studio 只作参考或独立工具（UI 是 AGPL-3.0），不进入闭源产品改造路径。
2. **只自研三个薄模块：**
   - **Advisor**：需求 → 硬过滤（许可证/模态/任务/目标内存）→ 能力打分 → Top 3 + 训练/依赖/评测/硬件计划；确定性规则 + 版本化知识库，LLM 只做解析/解释。
   - **Packs**：`core/advisor/train-cuda/train-client/infer-*/eval/export-gguf/edge-*` 能力包；独立 venv、预检、marker、手工步骤登记、离线包；默认 dry-run。
   - **Edge Export**：合并 LoRA → GGUF Q4/Q5/Q8 → llama.cpp/Ollama；RKLLM/Jetson/LiteRT 作为后续扩展。
3. **单用户架构大幅简化：** 不做多用户、RBAC、配额、多租户、K8s、PostgreSQL/Redis 集群；默认 **原生 venv + systemd --user**，Docker 可选；只监听 `127.0.0.1`，远程访问用 SSH 隧道。
4. **推荐器规则与知识库已落地：** 19 个模型、17 个任务、10 个许可证、11 种训练 GPU（含 T4 单卡/双卡）、11 种目标设备；工业售后 8GB 目标 Top1 为 **Qwen3.5-4B Q4_K_M（8192 ctx，约 4.05GB）**，16GB 目标 Top1 为 **Qwen3.5-9B**，OCR Top1 为 **DeepSeek-OCR-2**。
5. **先验证再扩展：** 3–5 天在 Ubuntu GPU 上跑通“Qwen3.5-4B LoRA → 评测 → GGUF → llama.cpp”；随后 1–2 周做 Advisor 页面/能力包，再评估 fork TrainBench 做前端集成。
6. **当前验证边界必须说清：** 已在 Windows Python 3.11 + FastAPI TestClient 与 WSL Ubuntu 24.04 上跑通 Advisor 22 项测试、`/health`、`/api/recommend`；已在 WSL Ubuntu 24.04（无 GPU）跑通环境体检、Shell 语法、packctl 计划、`core`+`advisor` 安装与 `smoke_test.sh`（5 通过 0 失败，TrainBench 未运行仅警告）；**GPU 训练、TrainBench 实机启动、systemd 实际启动、Docker 构建、RKLLM/Jetson/LiteRT 真机转换、Kaggle 2×T4 均未验证**。详见 §10 与 [`15-Kaggle双T4开发与Cloudflare发布.md`](15-Kaggle双T4开发与Cloudflare发布.md)。

---

## 1. 范围、角色与约束

### 1.1 目标

- 在 Ubuntu 22.04/24.04 单机上，单用户完成：
  1. 输入业务需求（领域、任务、模态、训练机、目标设备、商用/许可约束、偏好）；
  2. 得到可解释的 base 模型 Top 3、量化/上下文/内存估算、训练硬件与目标硬件建议；
  3. 查看依赖能力包计划（大小、GPU、venv、手工步骤），按需下载/安装；
  4. 用 TrainBench/ms-swift 完成数据准备、LoRA/SFT、评测、合并/量化/导出；
  5. 在 PC 或边缘设备上运行（首期 GGUF + llama.cpp/Ollama）；
  6. 修改知识库、规则、能力包、页面和后端，保留上游升级能力。

### 1.2 非目标（本期明确不做）

- 多用户、登录、RBAC、配额、计费、多租户隔离；
- Kubernetes、分布式控制面、高可用、跨机调度平台；
- 自研训练引擎、量化内核、推理引擎；
- 一键覆盖 RKLLM/Jetson/LiteRT 的全部模型转换（只登记能力包与手工步骤）；
- 自动采购/自动下单/云 GPU 账单管理；
- 对模型质量、许可证、合规作法律担保。

### 1.3 典型用户故事

| 编号 | 用户故事 | 验收 |
| --- | --- | --- |
| US1 | 我输入“工业空压机售后，8GB 迷你主机，RTX 4060 Ti 16GB，商用，图/文”，希望知道该选哪个模型、需要多少显存/内存、怎么训练 | 返回 Top3、量化/上下文、训练计划、风险 |
| US2 | 我想手动换模型或换量化，不想被推荐锁死 | 推荐结果可覆盖；后续表单可编辑 |
| US3 | 我想只下载需要的依赖，不想装一堆无关 CUDA 包 | 能力包按需选择，plan 显示大小/GPU/步骤 |
| US4 | 我想上传领域语料，训练并评测，导出到 8GB 设备 | TrainBench 任务、评测门禁、GGUF 产物 |
| US5 | 我后续要加新模型、新任务、新硬件或新边缘平台 | 只改 YAML/插件/脚本，不改上游核心 |
| US6 | 我在无 GPU 机器上先用 Advisor，之后再上 GPU | 轻量安装 core+advisor；无 GPU 只给 warning |

### 1.4 设计原则

1. **需求驱动**：从业务需求/目标设备出发，而不是从“选一个模型、调超参”开始。
2. **确定性推荐 + 版本化知识库**：推荐可复现、可解释；LLM 只做自然语言解析/解释，不参与硬过滤。
3. **薄层优先**：自研代码尽量独立服务/目录，少改上游核心；训练/量化/评测能力复用 Apache-2.0 项目。
4. **可复现**：需求 JSON、推荐结果、能力包 manifest、任务 `run.sh`、评测报告全部落盘。
5. **许可自主**：优先 Apache-2.0/MIT；模型/数据/教师许可分别登记；不把 AGPL UI 引入闭源产品路径。
6. **单用户安全**：默认只监听 `127.0.0.1`；不暴露公网；GPU/数据/密钥都在本机。
7. **估算不是实测**：所有显存/内存/速度/GPU 小时都标注“估算”，上线前用真机复测。

### 1.5 成功标准（建议）

| 指标 | 目标 |
| --- | --- |
| 首次 Advisor 响应 | ≤2 秒（本机，规则引擎） |
| 首次成功训练时间（新用户） | ≤1 天（含依赖安装与数据上传） |
| 目标矩阵内依赖安装成功率 | ≥90% |
| 推荐采纳率 | ≥60%（用户选 Top3 之一或未手动改） |
| 训练完成到端侧可运行 | ≤1 小时（GGUF 导出 + llama.cpp） |
| 评测门禁覆盖 | 100%（导出前必须过领域/安全/性能检查） |
| 故障可恢复 | 任务有日志、失败可重试、venv/marker 可回滚 |

---

## 2. 方案选型

### 2.1 候选对比（2026-12-30）

| 候选 | 定位/许可 | 已做得好的 | 关键缺口 | 结论 |
| --- | --- | --- | --- | --- |
| **TrainBench + ms-swift 5** | Web 工作台；Apache-2.0 | Train/Eval/Export/Deploy/Script/Workflow；显存估算/并行规划；local/Ray/remote；AutoResearch；中英双语 | 无需求→硬件采购/TCO；无能力包；无边缘 NPU；项目较新 | **首选基座** |
| **LLaMA-Factory WebUI** | 训练框架 + Gradio UI；Apache-2.0 | 成熟、100+ 模型、训练/评测/对话/导出 | 参数表单偏工程；无需求/硬件推荐、无依赖管理、无边缘部署 | **第二后端/备选基座** |
| **Unsloth Studio / Desktop** | 本地无代码训练/运行；UI AGPL-3.0、Core Apache-2.0 | 500+ 模型；Data Recipes；自动填超参；训练监控；跨平台 | 无需求/硬件规划；无边缘 NPU；AGPL UI 不宜闭源分发 | **参考/独立工具**；Core 可作加速后端 |
| H2O LLM Studio | 无代码 GUI；Apache-2.0 | 无代码训练、实验对比、导出 HF | 官方要求 Ubuntu + NVIDIA + 128GB+ RAM；Qwen3.5/Gemma 4 有加载 bug（第三方索引，需复核） | 不推荐 |
| AutoTrain | 无代码/云；Apache-2.0 | 多任务训练 | 官方已宣布不再维护 | 不选 |
| Pinokio | AI 应用启动器；MIT | 一键隔离安装/更新/回滚 | 不是训练工作流 | 依赖包 UX 参考 |
| 自研薄层 + ms-swift/LLaMA-Factory | 自研 + Apache-2.0 后端 | 完全自主、轻量 | 工作流/评测/日志/对比要自己补 | TrainBench 不合适时的备选 |

### 2.2 为什么首选 TrainBench + ms-swift

- **工作流完整度最高**：Train/Eval/Export/Deploy/Script 五类任务、任务目录 `run.sh`、任务状态落盘、关闭页面不影响运行；这正是“训练工作流”的地基。
- **Qwen/DeepSeek 生态最贴**：ms-swift 5 支持 Qwen3.5/3.6/3.8/4、DeepSeek 等；`twinkle-server`/`twinkle-client` 与 `swift --mode remote` 支持后续训练/UI 分离。
- **Apache-2.0**：可改造、可分发，适合长期自主定制。
- **可脱离 UI 复现**：每个任务目录有 `run.sh`，配置/命令可版本化；这比“只能在页面里点”的工具更适合长期维护。
- **显存估算/并行规划/AutoResearch/工作流画布**：这些能力自研成本高，先复用。

### 2.3 为什么不是 Unsloth Studio 作为基座

- UI 是 **AGPL-3.0**：单用户自用没问题，但若未来要闭源分发/对外服务，改造 UI 会带来许可证约束；TrainBench/LLaMA-Factory 是 Apache-2.0，长期更稳。
- 定位偏“本地桌面/无代码运行+训练”，缺少需求→硬件推荐、目标设备规划、依赖能力包、边缘 NPU 部署。
- 其 **Unsloth Core（Apache-2.0）** 可作为加速后端；其 Data Recipes/安装器/回滚 UX 值得借鉴，但不在本工程中复制代码。

### 2.4 版本与上游风险

- TrainBench 是 2026 年较新的项目，依赖 `ms-swift >5.0.0-dev`；API/包名/启动方式可能变化。启动工程用脚本隔离调用点，升级时只改 `scripts/` 与少量集成代码。
- ms-swift 5 在 2026 年仍可能处于 dev 分支；安装 manifest 中未硬钉死所有版本，需按官方安装矩阵调整。
- TrainBench 官方 Dockerfile 默认装 **CPU 版 torch**；本机 GPU 训练需改 CUDA 构建或基于 ms-swift CUDA 镜像再装 Node/TrainBench（见 §6.3）。
- 上游 LICENSE/NOTICE 必须保留；fork 前再核对 README/LICENSE 与依赖许可。

---

## 3. 总体架构

### 3.1 组件图

```text
Ubuntu 单机（单用户）
┌─────────────────────────────────────────────────────────────────────┐
│ 浏览器（本机）                                                       │
│   ├─ TrainBench Web UI（React 18 + Node/Vite，Apache-2.0）           │
│   │    ├─ 原生：Train / Eval / Export / Deploy / Script / Workflow   │
│   │    └─ 规划中：需求向导 / 推荐卡片 / 能力包 / 端侧导出             │
│   └─ Advisor 演示页（最小 HTML；生产 UI 可并入 TrainBench）          │
├─────────────────────────────────────────────────────────────────────┤
│ 本地服务层                                                           │
│   ├─ TrainBench 控制面/任务执行器（Node/Vite；任务状态落盘）          │
│   ├─ Advisor（FastAPI，127.0.0.1:8765；规则引擎 + KB）               │
│   ├─ Packs（CLI：packctl；venv/marker；默认 dry-run）                │
│   └─ Edge Export（首期脚本/手工步骤；后续转换服务）                   │
├─────────────────────────────────────────────────────────────────────┤
│ 训练/推理引擎层                                                      │
│   ├─ ms-swift 5（train-cuda venv；本地 GPU）                         │
│   ├─ twinkle-server / swift --mode remote（可选，分离训练）           │
│   └─ llama.cpp / Ollama（目标端推理）                                │
├─────────────────────────────────────────────────────────────────────┤
│ 数据与状态（本地文件，可备份）                                        │
│   ├─ $EDGE_HOME/state/venvs/          独立 venv                      │
│   ├─ $EDGE_HOME/state/packs/          marker（安装/手工步骤）         │
│   ├─ $EDGE_HOME/state/trainbench/     TRAINBENCH_HOME                │
│   ├─ $EDGE_HOME/state/models/         模型缓存（可选）                │
│   ├─ $EDGE_HOME/state/datasets/       数据集                          │
│   └─ $EDGE_HOME/state/reports/        推荐/评测/导出记录              │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.2 组件职责

| 组件 | 职责 | 不负责 | 扩展点 |
| --- | --- | --- | --- |
| TrainBench | Web 工作台、任务创建/监控、训练/评测/导出/部署、工作流画布 | 需求推荐、能力包、边缘工具链 | 插件/外部插件、前端页面、任务执行器、AI 助手 |
| ms-swift 5 | 训练/评测/导出/部署引擎；Qwen/DeepSeek 支持 | UI、依赖管理 | 训练后端适配器、自定义 dataset/plugin |
| Advisor | 需求校验、硬过滤、打分、量化/上下文估算、Top3、计划 | 真实性能测量、法律意见 | KB YAML、规则权重、API、前端页面 |
| Packs | 能力包 manifest、依赖解析、预检、venv 安装、marker | 自动解决所有 CUDA 兼容 | 新包 manifest、离线包、容器化 |
| Edge Export | LoRA 合并、GGUF 转换/量化、llama.cpp/Ollama 启动包 | 训练、通用推理引擎 | 设备 profile、RKLLM/Jetson/LiteRT 适配器 |
| 本地存储 | 文件/SQLite（可选） | 多租户数据库 | 备份、清理、配额（单用户可选） |

### 3.3 端到端流程

```text
[1] 需求 JSON / 表单
      │  validate
      ▼
[2] Advisor（硬过滤 → 打分 → 量化/上下文 → Top3 + 计划）
      │  用户确认或手动覆盖
      ▼
[3] Packs（plan → 用户确认 → install --execute --yes）
      │  venv/marker
      ▼
[4] 数据准备（文档/JSONL → 清洗/脱敏/去重/切分 → 数据卡）
      │
      ▼
[5] TrainBench 训练任务（ms-swift；LoRA bf16；local/remote）
      │  run.sh + 日志 + checkpoint
      ▼
[6] 评测（领域金集 + JSON/工具/安全 + 延迟/内存）
      │  门禁
      ▼
[7] 导出（合并 LoRA → GGUF Q4/Q5/Q8 → llama.cpp/Ollama）
      │
      ▼
[8] 目标设备真机验证（内存/延迟/质量/离线）
```

### 3.4 部署形态

| 形态 | 适用 | 优点 | 注意 |
| --- | --- | --- | --- |
| **原生 venv + systemd --user（默认）** | 单机、单用户、本机 GPU | 简单、GPU 直通、易调试 | 需要管理 venv/驱动；脚本要幂等 |
| Docker Compose（可选） | 只容器化 Advisor，或团队已有容器规范 | 隔离、易回滚 | TrainBench GPU 需 CUDA 构建；Dockerfile 默认 CPU torch |
| 训练/UI 分离（可选） | 训练机在别处/多卡 | 本机无 GPU 也能用；后续扩展 | 需 `twinkle-server` + 客户端；单用户非必须 |
| 自研薄层 + 直接调用 ms-swift/LLaMA-Factory | TrainBench 评估不合适 | 完全自主、依赖少 | 工作流/日志/评测要自己补 |

### 3.5 存储与路径

| 路径/变量 | 默认 | 说明 |
| --- | --- | --- |
| `EDGE_HOME` | `~/edge-workbench` | 状态/venv/模型/数据根目录 |
| `EDGE_WORKBENCH_HOME` | `$EDGE_HOME/state` | Packs 的 venv/marker 根；Advisor 不依赖 |
| `STATE_DIR` | `$EDGE_WORKBENCH_HOME` | 同上 |
| `TRAINBENCH_HOME` | `$EDGE_HOME/state/trainbench` | TrainBench 任务状态；关闭页面不丢任务 |
| `TRAINBENCH_NPM_PREFIX` | `$EDGE_HOME/npm` | 单用户 npm 全局前缀（避免 sudo） |
| `TRAINBENCH_SRC` | `$EDGE_HOME/upstream/trainbench` | 源码模式 |
| `SWIFT_PYTHON` | `$EDGE_HOME/state/venvs/train-cuda/bin/python` | TrainBench 子进程使用的 Python |
| `PORT` / `HOST` | `3000` / `127.0.0.1` | TrainBench |
| `ADVISOR_PORT` / `ADVISOR_HOST` | `8765` / `127.0.0.1` | Advisor |
| `HF_HOME` / `MODELSCOPE_CACHE` | 用户默认/可覆盖 | 模型缓存；建议放数据盘 |

### 3.6 网络与单用户安全

- 默认只绑定 `127.0.0.1`；远程访问用 SSH 隧道（`ssh -L 3000:127.0.0.1:3000 -L 8765:127.0.0.1:8765 user@host`）。
- TrainBench 官方文档明确：有任务执行权限的工作台不应直接暴露给不可信网络；单用户也不例外（本机浏览器/插件/模型输出都可能带来风险）。
- 不要把 Hugging Face/ModelScope token、教师 API key 写入 manifest、镜像层或 Git；用环境变量/secret 文件，权限 600。
- 训练数据可能含 PII：默认本地处理；调用外部教师 API 前脱敏并确认合规。
- 能力包只从 manifest 的受控源安装；外部仓库只登记手工步骤，不自动执行任意脚本。

---

## 4. Advisor 设计

### 4.1 输入：requirement JSON

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `domain` | string | 是 | 领域，如“工业空压机售后” |
| `goal` | string | 否 | 目标描述（可给 LLM 解析/展示用） |
| `tasks` | string[] | 是 | 任务列表，见 `advisor/kb/recipes.yaml`：qa/sop/json_extraction/tool_calling/image_qa/video_qa/ocr/doc_parsing/reasoning/math/coding/summarization/classification/rag/asr/audio_qa/tts |
| `modalities.input` | string[] | 是 | text/image/audio/video |
| `modalities.output` | string[] | 是 | text/speech |
| `language` | string[] | 否 | 如 `zh-CN` |
| `data` | object | 否 | 样本数、原始文档数、是否有标注、PII、能否出网 |
| `training_machine` | object | 否 | `os/gpu/vram_gb/ram_gb/disk_free_gb/cuda`；缺省按无 GPU |
| `target_device` | object | 是 | `type/os/ram_gb/vram_gb/cpu/offline/max_latency_ms/concurrency`；至少给 ram_gb 或 vram_gb |
| `constraints.commercial` | bool | 建议 | 未给按非商用处理并 warning |
| `constraints.strict_license` | bool | 否 | true 时排除条件许可（conditional） |
| `constraints.license_allow` | string[] | 否 | 非空时仅允许列表内许可证 |
| `constraints.region` | string | 否 | 地区（如 CN），用于展示/后续合规扩展 |
| `constraints.need_*` | bool | 否 | need_thinking/tool_calling/vision/audio/long_context |
| `preferences.allow_cloud_gpu` | bool | 否 | 本机显存不足时是否允许云 GPU |
| `preferences.allow_teacher_api` | bool | 否 | 是否允许教师 API 蒸馏 |
| `preferences.training_method` | string | 否 | auto/lora/qlora/full；当前规则主要用 lora_bf16 |
| `project_id` | string | 否 | 项目标识，用于落盘/审计 |

示例：[`examples/requirement_compressor.json`](../03-示例工程/ubuntu-workbench/examples/requirement_compressor.json)。

### 4.2 输出：recommendation JSON（摘要）

```json
{
  "ok": true,
  "knowledge_base_version": "2026-12-30",
  "validation": {"valid": true, "errors": [], "warnings": []},
  "feasibility_warnings": [],
  "recommended": [
    {
      "rank": 1,
      "name": "Qwen3.5-4B",
      "score": 0.92,
      "license_id": "apache-2.0",
      "suggested": {"quant": "Q4_K_M", "context_tokens": 8192, "memory_estimate_gb": {"total_gb": 4.05}, "usable_gb": 5.5, "tight": false},
      "training_hw": {"local_fit": true, "min_vram_gb": 10, "training_machine_vram_gb": 16, "note": "本机显存可做 bf16 LoRA"},
      "reasons": ["覆盖 100% 的任务：...", "目标设备 8GB 可运行 Q4_K_M..."],
      "risks": ["Qwen3.5 不建议 QLoRA；显存不足优先降序列长度或换更小模型", "..."]
    }
  ],
  "training_plan": {"backend": "ms-swift", "method": "lora_bf16", "local_fit": true, "suggested_gpu": "..."},
  "dependency_plan": {"required": ["core", "advisor", "eval", "export-gguf", "train-cuda"], "optional": ["infer-cuda"], "estimated_download_gb": 13.2},
  "data_plan": {"format": "JSONL messages / ShareGPT", "gold_set": "100–300 条起步"},
  "evaluation_plan": [{"task": "qa", "metrics": ["pass_rate", "keyword_recall", "latency_p95_ms"]}],
  "hardware_advice": {"training_machine": {}, "target_device": {}, "upgrade_options": []},
  "speech_addons": [],
  "next_steps": ["确认推荐或手动覆盖", "..."]
}
```

> 实际 JSON 更长；完整字段以 `advisor/recommender.py` 输出为准。

### 4.3 推荐流程

1. **校验**：必填字段、类型、范围；缺失返回 `valid=false` 与可读错误；API 返回 400。
2. **硬过滤**：
   - 输入模态是模型输入模态的子集，输出模态同理；
   - 任务至少与模型 `tasks` 有一个重叠（`coverage>0`）；
   - 许可证：商用/严格/allowlist 规则；
   - 目标内存：`target_min_ram_gb <= target_mem`；
   - 必需特性（`need_thinking` 等）至少命中一个（若指定）。
3. **打分**：任务覆盖、质量档位、特性、目标适配、许可证、训练可行性加权。
4. **量化/上下文**：按目标内存选 Q8_0/Q4_K_M，必要时缩小上下文；仍放不下标 `tight`。
5. **Top3 排序**：同分时更小参数优先；`tight` 候选降权 15%。
6. **计划生成**：训练、依赖、数据、评测、硬件、语音外挂、下一步。
7. **返回**：Top3 + 理由/风险 + 全局 `feasibility_warnings`。

### 4.4 打分权重

| 维度 | 权重 | 说明 |
| --- | ---: | --- |
| 任务覆盖 | 0.30 | `len(需求任务 ∩ 模型任务) / len(需求任务)`；覆盖全部任务的模型明显占优 |
| 质量档位 | 0.25 | `quality_tier / 5`；用于区分同尺寸/同任务模型 |
| 特性 | 0.15 | 必需特性命中率；无必需特性时为 1.0 |
| 目标适配 | 0.10 | 目标最小内存/目标内存 ≤0.75 →1.0；否则 0.9 |
| 许可证 | 0.10 | Apache/MIT=1.0；条件许可=0.4–0.6；非商用=0（已被硬过滤） |
| 训练可行性 | 0.10 | 本机可训=1.0；云 GPU=0.85；教师 API=0.5；CPU 小模型=0.45；否则 0.25 |

**为什么目标适配权重不高？** 如果权重太高，8GB/16GB 目标会永远选最小模型；实际用户更看重“放得下且质量更高”。因此目标内存是硬过滤，适配只在同档内微调；`tight` 再降权并给风险。权重可在 `recommender.py` 调整，但需用金集/用户反馈校准。

### 4.5 许可证规则

- `licenses.yaml` 每个许可证含 `commercial: true|conditional|false`、`score`、`notes`。
- `constraints.commercial=true`：
  - `false`：硬过滤；
  - `conditional`：`strict_license=true` 时硬过滤；否则允许进入候选并给 warning/risk；
  - `true`：允许。
- `license_allow` 非空：许可证 id 不在列表 → 硬过滤（优先于 commercial 规则）。
- 未给 `commercial`：按非商用处理 + validation warning；商用场景必须显式 `true`。
- 例：LFM3-Omni-2B 是 `lfm-open-1.0`（年收入 ≥1000 万美元不在授权范围）；商用且严格模式会被排除，非严格模式保留但带风险。
- 注意：许可证判断是工程辅助，不是法律意见；商用/严格模式需法务复核官方原文。

### 4.6 训练可行性

- `lora_bf16_vram_gb` 是模型级粗估；本机 `training_machine.vram_gb >= 需求` → 可训（1.0）。
- 不足时：`allow_cloud_gpu` → 0.85（建议云 GPU）；`allow_teacher_api` → 0.5（教师蒸馏）；无 GPU 且 ≤2B 小模型、RAM≥16GB → 0.45（CPU 慢速调试）；否则 0.25。
- 不硬过滤：即使本机不可训，只要目标设备可运行，仍返回候选，但给 `feasibility_warnings` 和风险；这符合“先选型、再解决算力”的流程。
- Qwen3.5 不建议 QLoRA：`training.qlora_recommended=false` 时风险里提示“显存不足优先降序列/换小模型”，而不是推荐 QLoRA。

### 4.7 量化与上下文估算

- 目标内存 `target_mem`：目标设备有 `vram_gb>0` 用显存，否则用 `ram_gb`（统一内存设备也用 ram）。
- 可用内存：`usable = max(1.0, target_mem - 2.5)`（给 OS/运行时留 2.5GB）。
- 上下文建议：≥24GB→32768；≥16GB→16384；≥8GB→8192；≥4GB→4096；否则 2048；不超过模型上限。
- 内存估算：
  - 权重 = `quant_sizes_gb[quant]`；
  - mmproj = `mmproj_gb`；
  - KV = `kv_kib_per_token * ctx / 1,048,576` GB；
  - 开销 = `0.3 + 10% * (权重 + mmproj)`；
  - 总占用 = 权重 + mmproj + KV + 开销。
- 先试 Q8_0：总占用 ≤ usable → Q8_0；否则 Q4_K_M；若 Q4 仍放不下，逐次减半上下文（最低 2048）；仍放不下标 `tight=true`。
- 例：Qwen3.5-4B，8GB 目标，Q4_K_M：权重 2.55 + mmproj 0.63 + KV(8192) 0.25 + 开销 0.62 ≈ 4.05GB；Q8_0 约 5.83GB > 5.5GB，因此选 Q4_K_M。
- 注意：这些是**规划估算**；视觉 token、长上下文、运行时开销、驱动/框架差异可能让实际高 10–30%；上线前用真机峰值内存/延迟复测。

### 4.8 知识库

| 文件 | 内容 | 维护要点 |
| --- | --- | --- |
| `advisor/kb/models.yaml` | 19 个模型：参数、模态、上下文、许可证、任务、特性、量化大小、mmproj、KV/token、训练显存、目标最小内存、运行时、来源 | 新模型必须填许可证/量化/KV/训练显存；不要只写“支持” |
| `advisor/kb/licenses.yaml` | 10 个许可证：commercial/score/notes | 商用/条件/非商用三态；更新条款要写日期 |
| `advisor/kb/hardware.yaml` | 11 种训练 GPU（含 T4 单卡/双卡）、11 种目标设备 | 训练机/目标设备分开；目标内存以 requirement 为准 |
| `advisor/kb/recipes.yaml` | 17 个任务：方法、指标、建议样本、备注 | 任务指标要能落到评测脚本 |

维护流程：改 YAML → 跑 `python3 -m unittest discover -s advisor/tests -v` → 抽查 3 个场景 → 更新 `version`/来源 → 记录到 `06-来源存档`/`05-验证与记录`。

### 4.9 API

| 方法 | 路径 | 请求 | 响应 | 错误 |
| --- | --- | --- | --- | --- |
| GET | `/health` | — | `{status, service, version, knowledge_base_version, models}` | — |
| GET | `/api/kb/summary` | — | 计数、任务、许可证、免责声明 | — |
| GET | `/api/models` | `task`, `input`, `commercial` 查询参数 | 模型列表 | — |
| POST | `/api/validate` | requirement JSON | `{valid, errors, warnings}` | 200（校验结果在 body） |
| POST | `/api/recommend` | requirement JSON | recommendation JSON | 400（非法/无候选） |
| GET | `/` | — | 最小 HTML 演示页 | — |
| GET | `/docs` | — | OpenAPI/Swagger | — |

启动：`bash scripts/start_advisor.sh` 或 `uvicorn app:app --host 127.0.0.1 --port 8765`（在 `advisor/` 目录）。

### 4.10 LLM 解析/解释（可选）

- **MVP 不依赖 LLM**：需求表单/JSON 直接进入规则引擎；推荐可离线、可复现。
- 后续可在 Advisor 前加“自然语言 → requirement JSON”的解析器：
  - 用本地 Qwen3.5-4B/9B 或教师 API；
  - 输出必须过 JSON Schema/字段校验；
  - 解析失败回退到表单；
  - 解析器不参与硬过滤/打分，避免“模型推荐模型”的不可解释性。
- 解释增强：把 `reasons/risks` 交给 LLM 改写为业务语言，但保留原始规则理由与证据链接。

### 4.11 已验证推荐场景

| 场景 | Top1 | 关键结果 |
| --- | --- | --- |
| 工业售后、8GB、RTX 4060 Ti 16GB、商用、图/文 | Qwen3.5-4B | Q4_K_M、8192 ctx、约 4.05GB、本机可训 |
| 16GB、RTX 4090 24GB | Qwen3.5-9B | Q8_0、16384 ctx |
| 4GB、RTX 3060 12GB | Qwen3.5-0.8B | Q8_0、4096 ctx |
| 24GB、A100 80GB | Qwen3.8-27B / Qwen3.5-27B | Q4_K_M、32768 ctx；35B-A3B 标 tight |
| OCR + JSON、8GB | DeepSeek-OCR-2 | Q8_0、8192 ctx |
| 音频输入、16GB | Gemma 4 12B/E4B | 音频理解；ASR 作为外挂组件 |

---

## 5. Packs 设计

### 5.1 为什么是“能力包”而不是任意 pip 包

- 用户不需要理解 torch/CUDA/transformers 的版本矩阵；只需选择“本机 GPU 训练/远程训练/推理/评测/GGUF 导出/边缘平台”等能力。
- 每个包锁定一组验证过的版本组合（manifest），显示大小、GPU、系统包、venv、手工步骤。
- 独立 venv 避免 torch/CUDA 版本互相污染；marker 记录安装时间/版本/手工步骤，便于回滚和审计。
- 外部仓库/边缘工具链不自动执行；只登记，避免“安装器执行任意脚本”的供应链风险。

### 5.2 manifest 字段

| 字段 | 说明 |
| --- | --- |
| `id` | 能力包唯一标识 |
| `name` | 展示名 |
| `kind` | `pip` 或 `manual`（手工/外部工具链） |
| `venv` | venv 名称（`$EDGE_WORKBENCH_HOME/venvs/<name>`） |
| `depends_on` | 依赖包 id 列表；packctl 解析并排序 |
| `version` | 清单版本（日期） |
| `license` | 上游许可提示 |
| `python` | 适用 Python 版本 |
| `system_packages` | apt 包 |
| `pip_groups` | 每组 `{index_url?, packages[]}`；用于 CUDA/CPU 分源安装 |
| `external` | `{name,url,dest,note}`；只登记，不自动 clone |
| `manual_steps` | 手工步骤/人工说明；写入 marker |
| `manual_steps_blocking` | 是否把 `manual_steps` 计为待办（默认 `true`）；`train-kaggle` 的 T4/Kaggle 提示设为 `false`，仅展示、不阻塞 |
| `size_gb` | 下载/占用估算 |
| `gpu_required` | 是否要求 NVIDIA GPU |
| `arch` | 适用架构（如 x86_64/aarch64） |
| `notes` | 说明/限制 |

示例：[`packs/manifests/train-cuda.yaml`](../03-示例工程/ubuntu-workbench/packs/manifests/train-cuda.yaml)、[`packs/manifests/core.yaml`](../03-示例工程/ubuntu-workbench/packs/manifests/core.yaml)。

### 5.3 依赖图

```text
core
├─ advisor
├─ eval
├─ export-gguf
├─ train-cuda
├─ train-client
├─ infer-cuda
├─ infer-cpu
├─ edge-rknn（manual）
├─ edge-jetson（manual）
└─ edge-litert
```

- `train-cuda`/`infer-cuda` 需要 NVIDIA GPU；`train-client` 不装 CUDA，用于 remote。
- `edge-*` 只登记；真正转换在目标平台/对应主机上做。
- 依赖解析 DFS，检测未知包/环；安装顺序为拓扑序。

### 5.4 状态与 marker

- 位置：`$EDGE_WORKBENCH_HOME/packs/<id>.json`。
- 内容：id/version/installed_at/venv/manual_pending/manual_steps_blocking/manual_steps/external/skipped_apt/skipped_pip/notes。
- `status` 查看；`uninstall --execute --yes` 移除 marker；`--purge-venv` 才删除 venv（默认保留，防误删）。
- 注意：`manual_pending=true` 表示存在需要人工执行/确认的步骤；纯提示型说明（`manual_steps_blocking: false`，如 `train-kaggle` 的 T4 注意事项）仍写入 `manual_steps`，但不计为待办。安装后请按 marker 的 `manual_steps` 查看并记录。

### 5.5 命令与安全

```bash
python3 packs/packctl.py list
python3 packs/packctl.py plan --packs core,advisor
python3 packs/packctl.py plan --packs core,advisor,train-cuda --json
python3 packs/packctl.py status
python3 packs/packctl.py install --packs core,advisor --execute --yes
python3 packs/packctl.py uninstall --packs advisor --execute --yes
```

- `plan/list/status` 只读；`install` 默认 dry-run；`--execute` 必须加 `--yes`。
- 非 Ubuntu 默认拒绝执行（`--force` 仅测试）；需要 GPU 的包无 `nvidia-smi` 默认拒绝（`--force` 跳过检查）。
- `--skip-apt`/`--skip-pip` 用于已手工装好系统包/只登记场景；会写入 marker。已安装的包默认跳过；需要重装时加 `--reinstall`。
- `--skip-apt` 在最小化系统上可能缺 `python3-venv`；packctl 会尝试 `virtualenv` 兜底并给出修复提示。
- 外部仓库不会自动 clone；`export-gguf` 的 llama.cpp 构建、`edge-*` 的工具链都按 `manual_steps` 手工执行。

### 5.6 安装算法

1. 解析依赖，得到安装顺序；
2. 环境检查（Ubuntu/Python/GPU/磁盘/git）；
3. 每个包：apt（可跳过）→ 创建 venv（可 virtualenv 兜底）→ pip groups（可跳过）→ 登记 marker；
4. 失败即停止并保留已完成包的 marker；修复后从失败包重试（packctl 目前不自动跳过已装包；可手工 `--packs` 指定剩余包）；
5. 手工步骤写入 marker，用户按需执行。

### 5.7 离线/内网

- 完整离线包需要额外构建：把 wheelhouse、Node 离线包、模型权重、llama.cpp 源码/二进制按目标系统架构打包；当前启动工程只提供在线安装路径与 manifest。
- 内网可配置：
  - `PIP_INDEX_URL`/manifest 的 `index_url` 指向内部镜像；
  - `HF_ENDPOINT` 指向内部 Hugging Face 镜像；
  - `npm config set registry` 指向内部 npm；
  - 模型文件提前下载到 `$EDGE_HOME/state/models/`，训练时用本地路径。
- 离线包必须记录哈希/来源/版本；不要从不可信网盘拿权重。

### 5.8 回滚与升级

- 升级前备份 `$EDGE_WORKBENCH_HOME`（marker/venv）与 `$TRAINBENCH_HOME`（任务）；模型/数据另备。
- 回滚：`uninstall --packs <id>` 移除 marker；`--purge-venv` 删除 venv；重新安装旧 manifest（用 Git 版本/日期）。
- 不建议在同一个 venv 里混装 CUDA/ROCm/CPU torch；用独立包/独立 venv。
- 上游 TrainBench/ms-swift 升级：先在一个新 venv/新目录验证，再切 marker/启动脚本。

---

## 6. 端侧导出（Edge Export）与部署

### 6.1 首期链路

```text
LoRA checkpoint
  → merge（ms-swift / LLaMA-Factory）
  → HF safetensors
  → convert_hf_to_gguf.py（llama.cpp）
  → f16 GGUF
  → llama-quantize（Q4_K_M / Q5_K_M / Q8_0）
  → llama.cpp / Ollama
```

- 合并/导出参数以 ms-swift/TrainBench 的 Export 页面为准；命令行示例见 §8.9。
- 量化前后必须用领域金集对比；Q4_K_M 不是“通用最优”，长上下文/JSON/工具调用要复测。
- 视觉模型要保留 mmproj；音频/语音模型注意运行时不支持（如 Qwen3-ASR 流式仅 vLLM）。
- Ollama 需要 Modelfile；llama.cpp 用 `llama-cli`/`llama-server`；记录上下文、线程、GPU offload、批量等参数。

### 6.2 目标设备 profile

| 设备 | 建议模型 | 量化/上下文 | 备注 |
| --- | --- | --- | --- |
| 8GB 迷你主机/办公本 | Qwen3.5-4B（或 2B） | Q4_K_M；8192 起 | CPU 推理慢；2B/4B 短上下文更稳 |
| 16GB 迷你主机/笔记本 | Qwen3.5-4B/9B | Q4/Q5；16K 以内 | 9B 在 CPU 上很慢，需实测 |
| 16GB/24GB 独显 PC | Qwen3.5-9B/27B | Q4/Q5；按显存 | 注意 KV/mmproj/视觉 token |
| RK3588 16GB | Qwen3.5-0.8B/2B（W8A8/W4A16） | RKLLM/RKNN | 需 RKLLM 转换与真机；不要假设通用 GGUF 直接跑 NPU |
| Jetson Orin Nano 8GB | Qwen3.5-4B Q4（量级） | TensorRT/llama.cpp CUDA | 需 JetPack 版本匹配；实测 tok/s |
| 树莓派 5 8GB | 0.5B–2B Q4 | llama.cpp CPU | 延迟高；优先短上下文/小模型 |
| Apple 16GB/32GB | Qwen3.5-4B/9B/27B | Q4/Q5，MLX/llama.cpp Metal | 统一内存；KV 计入 |

### 6.3 RKLLM/Jetson/LiteRT（后续）

- `edge-rknn`：x86_64 Ubuntu 主机安装 RKNN/RKLLM 工具链，按目标板/运行时版本转换；当前只登记，需补转换脚本与真机验证。
- `edge-jetson`：在 Jetson 板上用 JetPack 自带 TensorRT/CUDA；x86 训练机只做模型准备；不要假设自动安装 TensorRT。
- `edge-litert`：LiteRT/AI Edge Torch 更适合视觉/语音小模型；LLM 端侧优先 llama.cpp；需逐模型验证。
- 扩展方式：新增设备 profile（YAML）+ 转换脚本 + 真机 bench 记录；不要把平台差异硬编码进 Advisor 规则。

### 6.4 评测与门禁

- 量化前/后：领域金集 pass rate、JSON 合法率、工具调用成功率、安全项、延迟 P95、峰值内存。
- 目标设备：TTFT、tokens/s、内存峰值、离线启动时间、长上下文/图片输入失败率。
- 门禁：领域/安全/性能不达标不允许导出或上线；保留坏例清单。

---

## 7. 与 TrainBench 的集成与扩展

### 7.1 TrainBench 原生能力映射

| 需求 | TrainBench 原生 | 自研补充 |
| --- | --- | --- |
| 训练/评测/导出/部署/脚本 | ✅ 五类任务 | 评测门禁/领域金集适配 |
| 显存估算/并行规划 | ✅ | 需求级目标设备估算（Advisor） |
| local/Ray/remote | ✅ | 能力包 train-cuda/train-client |
| 工作流画布/AutoResearch | ✅ | 可选业务模板 |
| 模型/数据集配置 | ✅ | 知识库/许可过滤 |
| 需求→模型/硬件推荐 | ❌ | Advisor |
| 依赖能力包 | ❌ | Packs |
| 边缘 NPU 部署 | ❌ | Edge Export |

### 7.2 集成路线（推荐先 A 后 B）

- **A. 旁路集成（MVP，1–2 周）**：
  - Advisor 独立 FastAPI + 演示页；TrainBench 原生页面负责训练/评测/导出；
  - 在 TrainBench 工作区/书签/文档里放 Advisor 链接；用户把 Advisor 结果手动填入训练表单；
  - 推荐结果落盘为 `requirement.json`/`recommendation.json`，任务目录记录 `advisor_snapshot`；
  - 不改上游代码，升级成本最低。
- **B. 前端页面集成（产品化，2–4 周）**：
  - fork TrainBench（Apache-2.0），在 `webui/` 增加“需求向导/推荐卡片/能力包/端侧导出”页面；
  - 页面调用 Advisor API；训练表单预填推荐模型/量化/方法；
  - 保留上游 LICENSE/NOTICE，改动以独立模块/补丁组织；定期 rebase。
- **C. 自研薄层 + 直接调用 ms-swift/LLaMA-Factory（备选）**：
  - 如果 TrainBench 的代码质量/升级频率/耦合度不可接受，切到 C；
  - Advisor/Packs/Edge 本来就是独立服务，迁移成本低；但训练/评测/日志/对比要自己补。

### 7.3 TrainBench 扩展点

- **外部插件**：TrainBench 文档提到 `--external_plugins` 注册插件源；具体接口以当前版本源码为准，升级前先核对。
- **任务目录 `run.sh`**：每个任务可脱离 UI 重放；把 Advisor 结果/能力包版本/数据版本写入任务目录，便于复现。
- **脚本任务**：自定义 Python/多文件入口可在 Scripts 页运行；适合数据清洗/评测适配器。
- **模型配置/OpenAI 代理**：部署后的模型可注册为 endpoint，供 Chat/评测使用。
- **工作流画布**：把“训练→评测→合并→导出”串成节点；自研组件可通过插件/脚本接入。
- **前端**：React 18 + Node/Vite；新增页面/路由/组件；如果只做旁路，不需要改上游。

### 7.4 数据契约

| 对象 | 文件/位置 | 关键字段 |
| --- | --- | --- |
| 需求 | `state/requirements/<project_id>.json` | requirement schema |
| 推荐 | `state/recommendations/<project_id>-<ts>.json` | recommendation JSON + KB version |
| 能力包 | `state/packs/<id>.json` | 版本、venv、手工步骤 |
| 任务 | `$TRAINBENCH_HOME` 下任务目录 | `run.sh`、日志、checkpoint、配置 |
| 评测 | `state/reports/<project_id>-eval.json` | 金集版本、指标、坏例 |
| 导出 | `state/exports/<project_id>/` | GGUF 路径、量化、哈希、llama.cpp 参数 |
| 数据卡/模型卡 | `state/cards/` | 来源、许可、PII、限制 |

### 7.5 上游同步

- 固定 TrainBench/ms-swift 的 commit/tag/版本；启动脚本/镜像记录版本。
- 自研代码尽量独立目录/独立服务；对上游的改动以补丁/分支管理，记录原因/升级步骤。
- 每次升级：跑 Advisor 单测 + 冒烟测试 + 至少 1 个真实训练/导出回归；保留 LICENSE/NOTICE。
- 不在上游仓库里放模型权重/数据/密钥。

### 7.6 前端页面建议

1. **需求向导**：领域/任务/模态/训练机/目标设备/许可/偏好；支持“加载示例/保存草稿/校验”。
2. **推荐结果**：Top3 卡片（分数、许可证、量化、内存估算、训练可行性、理由、风险）；“采用此模型/手动覆盖”。
3. **能力包**：必装/可选、大小、GPU、安装命令；plan 结果；安装状态/手工步骤。
4. **数据/训练**：跳转 TrainBench 训练页，预填模型/方法/数据；显示 Advisor 快照。
5. **评测/导出**：评测门禁结果；GGUF/Ollama 导出；目标设备 profile。
6. **设置**：知识库版本、权重、镜像、路径、许可策略。

### 7.7 单用户权限与安全

- 不需要登录/RBAC，但仍需：
  - 只监听 `127.0.0.1`；远程 SSH 隧道；
  - 文件权限（数据/密钥 600；state 目录 700）；
  - 能力包来源校验/哈希；外部脚本不自动执行；
  - 审计日志（谁在何时改了 KB/安装了包/训练了什么）——单用户也可用于复现。
- 如果未来要多人用，再引入认证/授权/配额/任务隔离；当前不要提前复杂化。

---

## 8. 操作步骤（Ubuntu 单机）

> 以下命令假设：Ubuntu 22.04/24.04、有 sudo、单用户、项目复制到 `~/edge-workbench/ubuntu-workbench`。  
> 无 GPU 也能先跑第 1–4 步（Advisor）；第 5 步之后需要 NVIDIA GPU 或改用 `train-client` + 云 GPU。  
> 所有“首次安装/训练/导出”命令都建议先看 `--help` 与官方文档；本手册中的命令在 Windows/WSL 无 GPU 环境只验证到“计划/语法/Advisor”，未验证 GPU 实跑。

### 8.0 推荐目录与端口

```text
~/edge-workbench/
├─ ubuntu-workbench/      # 本启动工程（脚本/Advisor/Packs）
├─ state/                 # venv、marker、TrainBench 任务、数据/报告
├─ upstream/trainbench/   # 可选：源码模式
└─ npm/                   # 单用户 npm 全局前缀
```

端口：TrainBench 3000、Advisor 8765；默认只监听 `127.0.0.1`。

### 8.1 步骤 1：复制工程与环境体检

```bash
mkdir -p ~/edge-workbench
cp -a /path/to/ubuntu-workbench ~/edge-workbench/ubuntu-workbench
cd ~/edge-workbench/ubuntu-workbench

bash scripts/check_ubuntu.sh
```

预期：Ubuntu、Python 3.10–3.13、磁盘、网络通过；无 GPU/Node/Docker 是警告。若 `ensurepip` 失败，先：

```bash
sudo apt-get update
sudo apt-get install -y python3-venv python3-pip
```

> WSL/最小化系统常见问题：`python3 -m venv` 报 ensurepip 不存在。`install_prereqs.sh` 会安装 `python3-venv`；packctl 也支持 `virtualenv` 兜底。

### 8.2 步骤 2：安装基础依赖

```bash
bash scripts/install_prereqs.sh
# 可选 Docker：
# bash scripts/install_prereqs.sh --with-docker
```

脚本会安装 `git/curl/build-essential/python3-venv/python3-pip/libssl-dev/pkg-config/cmake/ninja-build/jq`。**不会自动安装 NVIDIA 驱动**：

```bash
# 装好驱动并重启后确认
nvidia-smi
```

无 GPU：跳过驱动，继续 Advisor；训练用 `train-client` + 云 GPU/教师 API，或只做 CPU 小模型调试。

### 8.3 步骤 3：能力包预检与安装

```bash
# 先看计划（只读）
python3 packs/packctl.py list
python3 packs/packctl.py plan --packs core,advisor
python3 packs/packctl.py plan --packs core,advisor,train-cuda

# 轻量安装（Advisor 可运行；无 GPU 也能装）
python3 packs/packctl.py install --packs core,advisor --execute --yes

# 本机 GPU 训练（会下载 CUDA 版 torch，数 GB）
python3 packs/packctl.py install --packs core,advisor,train-cuda --execute --yes

# 或仅远程训练客户端
python3 packs/packctl.py install --packs core,advisor,train-client --execute --yes
```

说明：

- `core` 的 apt 依赖需要 sudo；若 `install_prereqs.sh` 已装好，可加 `--skip-apt`。
- `train-cuda` 的 CUDA wheel 版本（cu124/cu126/cu128）需按驱动与官方 PyTorch 矩阵调整；manifest 中 `cu124` 只是示例。
- 安装后看 marker：
  ```bash
  python3 packs/packctl.py status
  cat "$HOME/edge-workbench/state/packs/train-cuda.json" 2>/dev/null | jq
  ```
- 若 `train-cuda` 安装失败：先看 `nvidia-smi`、Python 版本、磁盘；修好后可只重跑 `--packs train-cuda`。
- 手工步骤（llama.cpp 构建、RKNN/Jetson 等）见 `plan` 输出与 manifest；packctl 不会自动执行外部脚本。

### 8.4 步骤 4：启动 Advisor 并验证

终端 A：

```bash
cd ~/edge-workbench/ubuntu-workbench
bash scripts/start_advisor.sh
```

终端 B：

```bash
curl -s http://127.0.0.1:8765/health | jq
curl -s http://127.0.0.1:8765/api/kb/summary | jq '.counts'

curl -s -X POST http://127.0.0.1:8765/api/recommend \
  -H 'Content-Type: application/json' \
  --data-binary @examples/requirement_compressor.json \
  | jq '{top: .recommended[0].name, quant: .recommended[0].suggested.quant, ctx: .recommended[0].suggested.context_tokens, warnings: .feasibility_warnings, deps: .dependency_plan.required}'
```

预期 Top1 为 `Qwen3.5-4B`，Q4_K_M，8192，约 4.05GB；`deps` 含 `train-cuda`（本机可训时）。浏览器打开 `http://127.0.0.1:8765/` 可看演示页；`/docs` 是 OpenAPI。

### 8.5 步骤 5：安装并启动 TrainBench

```bash
# 安装 Node（若缺）与 TrainBench npm 包；不会安装 ms-swift
bash scripts/install_trainbench.sh --mode npm

# 另一个终端启动
bash scripts/start_trainbench.sh --mode npm
```

说明：

- `install_trainbench.sh` 会检查 `train-cuda`（或 `train-client`）venv 里的 `ms-swift`；没有会警告/启动失败。
- npm 安装到 `$HOME/edge-workbench/npm`（单用户前缀），避免 sudo 全局污染。
- 启动脚本设置 `SWIFT_PYTHON`、`TRAINBENCH_HOME`、`USE_SWIFT_V5=1`，激活训练 venv；TrainBench 启动前会检查 `ms-swift >=5.0`。
- 默认 `PORT=3000`、`HOST=127.0.0.1`；以启动日志打印地址为准。若端口冲突：
  ```bash
  PORT=3001 bash scripts/start_trainbench.sh --mode npm
  ```
- 源码定制：
  ```bash
  bash scripts/install_trainbench.sh --mode source
  bash scripts/start_trainbench.sh --mode source
  ```
- 若 TrainBench 启动失败：先看 `swift --version`/`python -c "import swift"`、Node 版本、端口；不要直接暴露到公网。

### 8.6 步骤 6：数据准备

1. 建 **100–300 条领域金集**（覆盖核心/长尾/安全；独立于训练集）。
2. 收集 **1k–3k 条 SFT 数据**（问答、SOP、JSON 抽取、图像问答等）；清洗、脱敏、去重、按 group/时间切分 train/val/test。
3. 格式：ms-swift 常用 `messages`/ShareGPT JSONL；示例：

```json
{"messages":[{"role":"system","content":"你是空压机售后工程师助手，只依据手册回答；不确定时说明需要查阅资料。"},{"role":"user","content":"空压机排气温度过高，先检查什么？"},{"role":"assistant","content":"先确认环境温度与冷却水/风扇是否正常，再检查油位、油质和冷却器堵塞；若仍高温，按 SOP 停机并检查温度传感器。"}]}
{"messages":[{"role":"user","content":"把这条工单抽取为 JSON：{\"fault\":\"排气温度高\",\"action\":\"清洗冷却器\"}"},{"role":"assistant","content":"{\"fault\":\"排气温度高\",\"action\":\"清洗冷却器\"}"}]}
```

> 具体字段（`messages`/`conversations`、system 角色、图像占位符）以当前 ms-swift/TrainBench 版本为准；自定义数据集在 TrainBench 表单里注册/上传，或使用 `--dataset` 指向已注册数据集。数据工程细节见 [`02-数据工程实战.md`](02-数据工程实战.md)、[`03-领域适配训练实战.md`](03-领域适配训练实战.md) 与 [`03-示例工程/README.md`](../03-示例工程/README.md)。

### 8.7 步骤 7：训练（Qwen3.5-4B LoRA 示例）

**首选 TrainBench 页面**：Train 页 → 模型 `Qwen/Qwen3.5-4B` → tuner `LoRA` → 数据集 → BF16 → 选择本机 GPU → 提交；任务详情可看实时日志、loss/lr 曲线，任务目录有 `run.sh` 可重放。

等价命令示例（以官方当前参数为准；需在训练 venv 中运行）：

```bash
source "$HOME/edge-workbench/state/venvs/train-cuda/bin/activate"
export USE_SWIFT_V5=1
export CUDA_VISIBLE_DEVICES=0

swift sft \
  --model Qwen/Qwen3.5-4B \
  --attn_impl flash_attention_2 \
  --task_type causal_lm \
  --torch_dtype bfloat16 \
  --dataset data/compressor_sft.jsonl \
  --tuner lora --lora_rank 8 --lora_alpha 32 --target_modules all-linear \
  --num_train_epochs 3 \
  --per_device_train_batch_size 1 \
  --gradient_accumulation_steps 8 \
  --learning_rate 1e-4 \
  --max_length 2048 \
  --output_dir output/qwen35-4b-compressor
```

说明：

- `--attn_impl flash_attention_2` 需要 flash-attn 与兼容 GPU；装不上就改 `sdpa`/`eager` 并测速。
- 4B bf16 LoRA 在 RTX 4060 Ti 16GB 上约需 10GB 级显存（模型级估算；含数据/激活/优化器会波动）；9B 约 22GB，4090 24GB 偏紧；27B 约 56GB，建议云/多卡。
- Qwen3.5 不建议 QLoRA；显存不足优先降 `--max_length`、减 batch/累积、换小模型。
- 自定义数据集若 `--dataset` 需要注册 id，先在 TrainBench 表单/`--custom_dataset_info` 注册；不要直接把未验证字段塞进命令行。
- 训练完成后确认 checkpoint 路径、日志、GPU 峰值；把 `run.sh`、数据版本、Advisor 快照归档。

### 8.8 步骤 8：评测与门禁

- 在 TrainBench Eval 页选择模型 endpoint 或本地 checkpoint，加载领域金集/通用回归集/安全集；或使用 `swift eval --help` 查看当前版本参数。
- 建议指标：
  - QA/SOP：pass_rate、keyword_recall、must_include_rate、safety_coverage、latency_p95_ms；
  - JSON 抽取：json_valid_rate、field_accuracy；
  - 工具调用：tool_call_valid_rate、tool_call_success_rate；
  - OCR/文档：CER、字段准确率、表格结构准确率；
  - 通用回归：少量通用任务，防止灾难性遗忘；
  - 性能：目标设备 TTFT、tokens/s、峰值内存。
- 门禁：领域/安全/性能不达标不导出；保留坏例与失败原因。评测模板见 [`10-评估与验收.md`](10-评估与验收.md) 与 `04-模板与清单/`。

### 8.9 步骤 9：合并 LoRA、导出 GGUF

**首选 TrainBench Export 页**：合并 LoRA、量化/导出；具体按钮以当前版本为准。

命令行示例（未在本次环境实跑，仅作流程参考）：

```bash
# 1) 合并 LoRA（ms-swift/TrainBench 导出；参数以当前版本 --help 为准）
swift export --help

# 2) 准备 llama.cpp（手工步骤，packctl 不自动执行）
cd "$HOME/edge-workbench/ubuntu-workbench"
git clone https://github.com/ggml-org/llama.cpp external/llama.cpp
cmake -S external/llama.cpp -B external/llama.cpp/build -DCMAKE_BUILD_TYPE=Release
cmake --build external/llama.cpp/build -j

# 3) HF 目录 → f16 GGUF
python external/llama.cpp/convert_hf_to_gguf.py \
  /path/to/merged_model \
  --outfile model.f16.gguf --outtype f16

# 4) 量化（Q4_K_M / Q5_K_M / Q8_0 三选一，先评测）
external/llama.cpp/build/bin/llama-quantize model.f16.gguf model.Q4_K_M.gguf Q4_K_M
```

- 合并命令/参数以 ms-swift/TrainBench 当前版本为准；本手册不声称以上 `swift export` 示例可直接复制。
- 视觉模型要带 `mmproj`；音频/语音模型先确认目标运行时支持。
- 量化后必须用领域金集复测；记录 GGUF 哈希、量化类型、上下文、llama.cpp commit。

### 8.10 步骤 10：目标端运行

llama.cpp（CPU/GPU）：

```bash
# 示例：llama-server（新版二进制；旧版可能是 server/main）
external/llama.cpp/build/bin/llama-server \
  -m model.Q4_K_M.gguf \
  -c 8192 -t 8 --host 127.0.0.1 --port 8080

curl http://127.0.0.1:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"local","messages":[{"role":"user","content":"空压机排气温度高，先检查什么？"}]}'
```

Ollama（可选）：

```text
# Modelfile 示例（量化模型导入）
FROM ./model.Q4_K_M.gguf
PARAMETER num_ctx 8192
SYSTEM "你是空压机售后工程师助手；不确定时明确说明。"
```

```bash
ollama create compressor-assistant -f Modelfile
ollama run compressor-assistant "空压机排气温度高，先检查什么？"
```

- 目标端实测：内存峰值、TTFT、tokens/s、长上下文/图片输入；8GB 设备优先 4B Q4，CPU 推理会更慢。
- 远程访问 llama-server 时只绑定 `127.0.0.1`，或加认证/反向代理；不要裸奔。
- 视觉输入用 llama.cpp 的 multimodal 工具/服务（如 `llama-mtmd-cli`，以当前版本为准）；Ollama 的 mmproj 支持需按版本验证。

### 8.11 步骤 11：systemd 与日常运维

```bash
bash scripts/install_systemd.sh
systemctl --user start edge-advisor edge-trainbench
systemctl --user status edge-advisor edge-trainbench
journalctl --user -u edge-advisor -f
journalctl --user -u edge-trainbench -f
loginctl enable-linger "$USER"
```

- 单元固定指向 `~/edge-workbench/ubuntu-workbench`；自定义 `EDGE_HOME` 需手工改单元。
- TrainBench 单元默认 `--mode npm`；源码模式改 `ExecStart=... --mode source`。
- 日常：
  ```bash
  # 备份状态（模型/数据另备）
  tar -czf ~/edge-workbench-backup-$(date +%F).tgz \
    ~/edge-workbench/state/packs ~/edge-workbench/state/trainbench
  # 查看版本
  node --version; npm --version
  "$HOME/edge-workbench/state/venvs/train-cuda/bin/python" -c "import swift, importlib.metadata as m; print(m.version('ms-swift'))"
  ```
- 升级前备份；升级后跑 `bash scripts/smoke_test.sh` 与至少一个训练/导出回归。

### 8.12 常见问题排查

| 现象 | 可能原因 | 处理 |
| --- | --- | --- |
| `nvidia-smi` 不存在 | 驱动未装/未重启 | Ubuntu 附加驱动/NVIDIA 文档；装完重启；无 GPU 用 train-client |
| `python3 -m venv` 报 ensurepip 不存在 | 缺 `python3-venv` | `sudo apt-get install -y python3-venv`；或 `python3 -m pip install --user virtualenv`（packctl 兜底） |
| `install --execute` 报非 Ubuntu | 系统不是 Ubuntu | 用 Ubuntu 22.04/24.04；或仅 plan；`--force` 仅测试 |
| `train-cuda` 安装失败 | CUDA wheel/驱动/Python 版本不匹配 | 查 `nvidia-smi`、Python 3.10–3.13；按 PyTorch 官方矩阵改 `index_url`；先装驱动 |
| TrainBench 启动检查 ms-swift 失败 | 当前 Python 无 `ms-swift >=5.0` | 激活 `train-cuda`/`train-client` venv；确认 `import swift`；重装包 |
| 训练 CUDA OOM | 4B/9B 显存估算偏乐观/序列长/视觉 token | 降 `max_length`/batch、开梯度检查点、换小模型；Qwen3.5 不建议 QLoRA |
| 端口 3000/8765 被占用 | 旧进程/其他服务 | `ss -ltnp` 查看；改 `PORT`/`ADVISOR_PORT`；停旧进程 |
| 模型下载失败 | 网络/HF 不可达 | 配 `HF_ENDPOINT` 镜像、用 ModelScope、离线下载到 `state/models` |
| Qwen3.5 加载报未知架构 | llama.cpp/vLLM 版本旧 | 升级到支持 `qwen35` 的版本（2026-02 之后 llama.cpp；vLLM ≥0.17 量级，需核实） |
| 多模态 GGUF 不能看图 | 缺 mmproj/运行时不支持 | 带 mmproj；用支持多模态的 llama.cpp/Ollama 版本；或改用 vLLM |
| 视觉/长上下文实际内存超估算 | KV/视觉 token/运行时开销 | 降上下文/分辨率/张数；实测峰值；更新 KB 估算 |
| 许可证判断不符合预期 | 模型许可变化/字段错误 | 核对官方 LICENSE；改 `licenses.yaml`；严格模式人工复核 |

### 8.13 离线/内网部署要点

- 在线安装路径之外，离线需要准备：wheelhouse（按 Python/架构）、Node 离线包、npm 离线缓存、模型权重、llama.cpp 源码/二进制、`packctl` manifest。
- 镜像：`PIP_INDEX_URL`、`HF_ENDPOINT`、`npm config set registry`；模型/数据放 `$EDGE_HOME/state`。
- 校验：哈希/来源/日期；离线包不要混入未审计脚本；`packctl` 外部步骤仍需人工执行。
- 内网无法访问 GitHub 时，TrainBench/ms-swift/llama.cpp 源码与 npm 包需提前镜像；本启动工程未提供离线包构建脚本。

### 8.14 回滚与卸载

```bash
# 只移除 marker（保留 venv/数据）
python3 packs/packctl.py uninstall --packs advisor --execute --yes

# 删除 venv（谨慎；先确认没有任务在用）
python3 packs/packctl.py uninstall --packs advisor --execute --yes --purge-venv

# 停止 systemd 用户服务
systemctl --user stop edge-advisor edge-trainbench
systemctl --user disable edge-advisor edge-trainbench
```

- 回滚上游：切回旧 manifest/旧 commit/旧 venv；保留 marker 与日志。
- 回滚模型：保留旧 GGUF/checkpoint；目标设备切回旧模型；记录原因。

### 8.15 操作检查清单

- [ ] `bash scripts/check_ubuntu.sh` 通过（GPU 警告按路线处理）
- [ ] `install_prereqs.sh` 完成；`nvidia-smi` 正常（若本机训练）
- [ ] `packctl plan` 已看；`core,advisor,train-cuda`（或 train-client）安装成功
- [ ] Advisor `/health`、`/api/recommend` 正常；Top3 已人工确认/覆盖
- [ ] TrainBench 启动并检查 `ms-swift >=5.0`；`TRAINBENCH_HOME` 已落盘
- [ ] 金集 100–300 条；SFT 1k–3k；脱敏/去重/切分完成
- [ ] Qwen3.5-4B LoRA 训练完成；日志/`run.sh`/checkpoint 归档
- [ ] 评测门禁通过；坏例清单已记录
- [ ] 合并/GGUF/量化完成；量化前后评测对比
- [ ] 目标设备真机：内存/延迟/离线/质量通过
- [ ] 备份、许可证/模型卡/数据卡、回滚方案齐备

---

## 9. 自定义与扩展指南

### 9.1 加模型

1. 在 `advisor/kb/models.yaml` 新增条目，至少填齐：模态、上下文、许可证、任务、特性、质量档位、Q4/Q8 大小、mmproj、KV/token、训练显存、目标最小内存、运行时、来源；
2. 在 `licenses.yaml` 加许可证（若新）；
3. 跑单测 + 3 个场景（小目标/中目标/大目标）；
4. 更新 `version` 与来源记录；真机验证后再提高 `quality_tier`。

### 9.2 加任务/指标

- 在 `recipes.yaml` 加任务：`label/methods/metrics/suggested_samples/notes`；
- 在 `recommender.py` 的任务覆盖逻辑无需改（按字符串匹配）；
- 评测脚本/模板同步加指标；不要只加名字不加可执行评测。

### 9.3 加能力包

1. 在 `packs/manifests/` 新建 `<id>.yaml`，填 `id/name/kind/venv/depends_on/version/system_packages/pip_groups/external/manual_steps/size_gb/gpu_required/arch/notes`；
2. 在 `packctl list`/`plan` 验证依赖图与命令预览；
3. 在 `advisor/recommender.py` 的 `PACK_SIZES_GB` 与依赖计划里登记（若推荐器要自动推荐）；
4. 更新主设计文档/README；GPU/边缘包必须真机验证后再标“受测”。

### 9.4 加 API/规则

- API：在 `advisor/app.py` 加路由；请求/响应保持 JSON；错误用 400/422；更新 `/docs` 与测试；
- 规则：优先在 `recommender.py` 加纯函数 + 单测；权重变化要记录版本与理由；
- 许可证/商用规则涉及法律风险，改动需法务/合规确认；不要把“条件许可”默认当“可商用”。

### 9.5 集成 TrainBench 页面

- 旁路阶段：Advisor 独立页面 + TrainBench 链接；推荐结果 JSON 落盘，训练任务记录快照；
- 页面阶段：fork TrainBench，在 `webui/` 加路由/组件；调用 `/api/recommend`；表单预填模型/方法/数据；
- 后端阶段：把 Advisor 作为独立服务；需要时加 `/api/plan-packs` 或把 `packctl plan --json` 暴露为只读 API；
- 上游升级：保留 Apache-2.0 LICENSE/NOTICE；改动以独立模块/补丁；定期 rebase；不要改上游核心训练逻辑。

### 9.6 加边缘平台

- 新增 `edge-<platform>` manifest + 设备 profile（YAML）+ 转换脚本 + 真机 bench；
- 在 `recommender.py` 的 `target_device.type` 分支加推荐；
- 先在 x86 主机准备，再在目标板验证；记录工具链/runtime 版本与转换参数。

### 9.7 测试要求

- 新增/修改模型/规则：`python3 -m unittest discover -s advisor/tests -v`；
- 新增 pack：`packctl plan` +（在 Ubuntu 上）实际安装/卸载；不能只测 YAML；
- 新增 API：TestClient 测试 + 手动 curl；
- 新增前端/集成：至少 1 个真实任务回归（训练/评测/导出）；
- 文档：更新 README、主设计文档、导航/日志、来源/事实核验（若引用新事实）。

---

## 10. 测试、验证与验收

### 10.1 当前已验证（2026-12-30）

| 项目 | 环境 | 结果 |
| --- | --- | --- |
| Advisor YAML 加载 | Windows Python 3.11.9 | 通过：19 模型/17 任务/10 许可证/11 训练 GPU/11 目标设备 |
| Advisor 单元测试 | Windows Python 3.11 + WSL Ubuntu 24.04 Python 3.12 | **22 项通过**（含 API、T4 profile） |
| 推荐场景 | 8GB/16GB/4GB/24GB/OCR/音频/严格许可/无 GPU | Top1 与预期一致；无 GPU 给警告非空结果 |
| packctl list/plan | Windows + WSL Ubuntu 24.04 | 通过；依赖解析/警告/JSON 输出 |
| Ubuntu 环境体检 | WSL Ubuntu 24.04（无 GPU） | 通过（GPU/Node/Docker 为警告；ensurepip 检查） |
| Shell 语法 | WSL Ubuntu 24.04 | `bash -n` 全部通过 |
| Advisor API | Windows FastAPI TestClient + WSL curl | `/health`、`/api/kb/summary`、`/api/validate`、`/api/recommend` 通过；WSL Top1 Qwen3.5-4B/Q4_K_M/8192 |
| 轻量能力包安装 | WSL Ubuntu（无 sudo；virtualenv 兜底） | `core` + `advisor` 安装成功；marker 写入；pip 下载慢但完成 |
| `smoke_test.sh` | WSL Ubuntu 24.04 | 通过 5、失败 0（编译/单测/packctl plan/health/recommend）；TrainBench 未运行仅警告 |

### 10.2 尚未验证（不得声称已通过）

- GPU 训练：CUDA torch、ms-swift 5、Qwen3.5-4B LoRA 实跑、显存峰值；
- TrainBench 实机：Node 安装、npm 包启动、任务页、Export/Deploy、与 ms-swift 联动；
- systemd 单元：真实登录会话 `enable/start/status`；
- Docker：Advisor 镜像构建、Compose 启动、TrainBench GPU 镜像；
- 边缘：RKLLM/RKNN、Jetson TensorRT、LiteRT 转换与真机；
- 性能/质量：Advisor 估算 vs 实测；推荐模型 vs 领域金集；
- 离线包：wheelhouse/模型/Node 离线安装；
- 上游版本/价格/许可证：2026-12-30 快照，需复核。

### 10.3 如何补验证

1. 找一台 Ubuntu 22.04/24.04 + NVIDIA GPU（建议 16GB+ 显存）机器；
2. 按 §8 执行，记录每步耗时/错误/显存；
3. 跑 `bash scripts/smoke_test.sh` 与 Advisor 单测；
4. 训练 Qwen3.5-4B LoRA（2k 条、3 epoch、max_length 2048），记录峰值显存/时间；
5. 评测 → 合并 → GGUF Q4_K_M → llama.cpp/Ollama；记录内存/延迟；
6. 把结果写回 `05-验证与记录/` 与知识库（更新估算/权重）；
7. 再验证 systemd/Docker/边缘包。

### 10.4 验收标准（建议）

- Advisor：8GB/16GB/24GB/OCR/音频/严格许可/无 GPU 场景通过；API 400 错误可读；
- Packs：目标矩阵内 `plan` 无错误；Ubuntu 上 core+advisor+train-cuda 安装成功；marker/手工步骤可查；
- TrainBench：能启动、能创建 Qwen3.5-4B LoRA 任务、能看到日志/曲线、任务目录有 `run.sh`；
- 训练：4B bf16 LoRA 在 16GB 显存上成功；显存峰值与估算偏差记录；
- 评测：领域金集/JSON/安全/性能门禁可执行；
- 导出：GGUF Q4_K_M 可在 8GB 目标设备离线运行；
- 文档：操作步骤可复现；未验证边界明确；许可/来源/回滚齐备。

---

## 11. 风险与合规

| 风险 | 影响 | 缓解 |
| --- | --- | --- |
| 模型许可证变化/条件许可 | 商用/分发受限 | 版本化 `licenses.yaml`；严格模式；法务复核；保留来源 |
| 训练数据/教师输出许可 | 数据污染/商用风险 | 数据卡/来源/许可登记；PII 脱敏；教师条款审查 |
| 上游 TrainBench/ms-swift 变更 | 安装/接口失效 | 固定版本/commit；脚本隔离；升级回归；备选 LLaMA-Factory/自研薄层 |
| CUDA/驱动/Python 不匹配 | 安装失败/OOM | `check_ubuntu.sh`；manifest 版本矩阵；独立 venv；官方镜像 |
| 估算偏差 | 目标设备跑不动/延迟高 | 预留 2.5GB；标 `tight`；真机峰值/延迟实测；更新 KB |
| 供应链（pip/npm/外部脚本） | 恶意包/不可复现 | 受控源；哈希/锁版本；外部脚本不自动执行；离线包审计 |
| 单用户安全 | 本机服务被滥用/数据泄露 | 只监听 127.0.0.1；SSH 隧道；文件权限；不暴露公网 |
| 许可/合规判断错误 | 法律风险 | 工程辅助非法律意见；上线前法务/合规确认 |
| 边缘平台碎片化 | 转换失败/性能差 | 设备 profile；真机验证；先 GGUF/CPU/GPU，再 NPU |
| 自研薄层与上游重复 | 维护成本 | 只做上游缺的推荐/能力包/边缘；不重写训练/量化 |

**合规清单**：模型许可、数据许可/来源、教师 API 条款、PII/跨境、生成内容标识、出口/地区限制、第三方商标/署名（如 “Built with Llama” 等）、Apache-2.0 NOTICE。本文不构成法律意见。

---

## 12. 路线图

| 阶段 | 时间 | 目标 | 产出 |
| --- | --- | --- | --- |
| 0. 验证 | 3–5 天 | Ubuntu GPU 跑通 Qwen3.5-4B LoRA → eval → GGUF → llama.cpp | 验证记录、显存/延迟数据 |
| 1. Advisor | 1–2 周 | 需求向导 + Top3 + 硬件估算；旁路集成 | Advisor 页面/API、KB、单测 |
| 2. Packs | 1–2 周 | core/advisor/train-cuda/train-client/eval/export-gguf；plan/install/marker | 能力包、离线包方案 |
| 3. 数据/训练闭环 | 1–2 周 | 数据校验/评测门禁；TrainBench 任务；导出 | 端到端 demo、报告 |
| 4. 边缘导出 | 2–3 周 | 设备 profile；llama.cpp/Ollama；后续 RKLLM/Jetson/LiteRT | 导出脚本、真机 bench |
| 5. 产品化 | 持续 | fork TrainBench 页面集成；多后端（LLaMA-Factory/Unsloth Core）；AutoResearch/工作流 | 可维护的发布/升级流程 |

**决策点（2 周后）**：TrainBench 代码质量/升级频率/与 ms-swift 耦合度是否可接受？可接受 → fork 做前端集成；不可接受 → 自研薄层 + ms-swift/LLaMA-Factory（Advisor/Packs/Edge 可复用）。  
**MVP 范围**：只做 SFT LoRA、一个后端、一个目标设备、GGUF；不做多用户/RL/多后端/边缘 NPU。  
**产品化范围**：多后端、蒸馏、评测看板、边缘能力包、离线包、模型注册表、审计；届时再评估认证/多用户。

---

## 13. 参考来源

### 官方/上游（访问日期 2026-12-30）

- TrainBench GitHub（Apache-2.0）：https://github.com/modelscope/trainbench
- TrainBench 功能：https://modelscope.github.io/ms-swift-space/en/webui/features/
- TrainBench 快速上手：https://modelscope.github.io/ms-swift-space/en/webui/quick-start/
- TrainBench Dockerfile：https://raw.githubusercontent.com/modelscope/trainbench/main/Dockerfile
- ms-swift GitHub（Apache-2.0）：https://github.com/modelscope/ms-swift
- ms-swift 安装/硬件：https://modelscope.github.io/ms-swift-space/en/docs/latest/get-started/installation/
- ms-swift Server/Client：https://modelscope.github.io/ms-swift-space/en/docs/latest/interfaces/server-client/
- ms-swift Docker Images：https://modelscope.github.io/ms-swift-space/en/docs/latest/get-started/docker/
- LLaMA-Factory WebUI：https://llamafactory.readthedocs.io/en/latest/getting_started/webui.html
- Unsloth Studio 文档（UI AGPL-3.0 / Core Apache-2.0）：https://unsloth.ai/docs/new/studio.md
- Unsloth GitHub：https://github.com/unslothai/unsloth
- H2O LLM Studio 安装要求：https://docs.h2o.ai/h2o-llmstudio/get-started/set-up-llm-studio
- Hugging Face AutoTrain（停止维护）：https://huggingface.co/docs/autotrain/index
- Pinokio GitHub（MIT）：https://github.com/pinokiocomputer/pinokio
- llama.cpp GitHub：https://github.com/ggml-org/llama.cpp

### 本手册内部

- [`01-调研资料/12-Ubuntu单用户可定制训练工作台方案.md`](../01-调研资料/12-Ubuntu单用户可定制训练工作台方案.md)
- [`01-调研资料/11-端侧训练工作流平台竞品与方案.md`](../01-调研资料/11-端侧训练工作流平台竞品与方案.md)
- [`04-模板与清单/11-端侧训练工作流需求与推荐模板.md`](../04-模板与清单/11-端侧训练工作流需求与推荐模板.md)
- [`05-验证与记录/facts-workflow.md`](../05-验证与记录/facts-workflow.md)
- [`06-来源存档/sources-workflow.md`](../06-来源存档/sources-workflow.md)
- [`03-示例工程/ubuntu-workbench/README.md`](../03-示例工程/ubuntu-workbench/README.md)
- [`03-示例工程/ubuntu-workbench/advisor/kb/models.yaml`](../03-示例工程/ubuntu-workbench/advisor/kb/models.yaml)
- [`03-示例工程/ubuntu-workbench/packs/packctl.py`](../03-示例工程/ubuntu-workbench/packs/packctl.py)
- [`02-数据工程实战.md`](02-数据工程实战.md)、[`03-领域适配训练实战.md`](03-领域适配训练实战.md)、[`10-评估与验收.md`](10-评估与验收.md)
- [`00-手册总览与30分钟上手.md`](00-手册总览与30分钟上手.md)

---

## 14. 附录

### 14.1 环境变量

| 变量 | 默认 | 用途 |
| --- | --- | --- |
| `EDGE_HOME` | `~/edge-workbench` | 状态/venv/模型/数据根 |
| `EDGE_WORKBENCH_HOME` | `$EDGE_HOME/state` | Packs 状态根 |
| `TRAINBENCH_HOME` | `$EDGE_HOME/state/trainbench` | TrainBench 任务状态 |
| `SWIFT_PYTHON` | 训练 venv python | TrainBench 子进程 Python |
| `HOST`/`PORT` | `127.0.0.1`/`3000` | TrainBench 监听 |
| `ADVISOR_HOST`/`ADVISOR_PORT` | `127.0.0.1`/`8765` | Advisor 监听 |
| `TRAINBENCH_ALLOWED_HOSTS` | `localhost,127.0.0.1` | TrainBench 允许的 Host |
| `HF_ENDPOINT` | 官方 | Hugging Face 镜像 |
| `MODELSCOPE_CACHE` | 用户默认 | ModelScope 缓存 |
| `CUDA_VISIBLE_DEVICES` | 全部 | 训练/推理 GPU 选择 |
| `USE_SWIFT_V5` | 启动脚本设为 1 | ms-swift 5 开关（按当前版本） |

### 14.2 文件地图

| 文件 | 作用 |
| --- | --- |
| `advisor/recommender.py` | 规则引擎、量化/上下文估算、Top3 |
| `advisor/app.py` | FastAPI 接口与演示页 |
| `advisor/kb/*.yaml` | 模型/许可证/硬件/任务知识库 |
| `advisor/tests/test_recommender.py` | 22 项单测（含 API、T4/Kaggle） |
| `packs/packctl.py` | 能力包 list/plan/status/install/uninstall |
| `packs/manifests/*.yaml` | 12 个能力包清单（含 `train-kaggle`） |
| `scripts/check_ubuntu.sh` | 环境体检 |
| `scripts/install_prereqs.sh` | 基础依赖（可选 Docker） |
| `scripts/install_trainbench.sh` | Node + TrainBench 安装 |
| `scripts/start_advisor.sh` / `start_trainbench.sh` | 启动 |
| `scripts/smoke_test.sh` | 冒烟测试 |
| `scripts/install_systemd.sh` + `scripts/systemd/` | systemd --user |
| `docker/` | Advisor 容器 + TrainBench GPU 说明 |
| `examples/` | requirement 示例 |

### 14.3 术语

- **Advisor**：需求→模型/硬件/依赖推荐器。
- **Packs**：依赖能力包管理器。
- **Edge Export**：端侧导出/部署链路。
- **能力包（pack）**：一组受测依赖 + 安装/手工步骤。
- **marker**：`state/packs/<id>.json`，记录安装信息。
- **tight**：估算内存超过目标可用内存，仍保留候选但警告。
- **Q4_K_M / Q8_0**：GGUF 量化类型。
- **mmproj**：多模态投影权重文件。
- **KV cache**：推理时上下文缓存；随上下文长度增长。
- **TRAINBENCH_HOME**：TrainBench 任务状态目录。

### 14.4 快速命令卡

```bash
# 体检/安装
bash scripts/check_ubuntu.sh
bash scripts/install_prereqs.sh
python3 packs/packctl.py plan --packs core,advisor,train-cuda
python3 packs/packctl.py install --packs core,advisor,train-cuda --execute --yes

# 启动
bash scripts/start_advisor.sh
bash scripts/start_trainbench.sh --mode npm
bash scripts/smoke_test.sh

# 测试
python3 -m unittest discover -s advisor/tests -v

# systemd
bash scripts/install_systemd.sh
systemctl --user start edge-advisor edge-trainbench
```

---

> **边界声明**：本文给出的是 Ubuntu 单用户可定制工作台的设计与可运行 MVP 起点；GPU 训练/TrainBench 实机/边缘工具链仍需按 §10 补验证。所有性能、显存、价格、许可证数据均为 2026-12-30 快照或规划估算，上线前必须真机复测与法务/合规复核。
