# Ubuntu 单用户端侧训练工作台 · 启动工程

> 目标：在 **Ubuntu 单机、单用户** 环境里，把“需求 → base 模型/硬件推荐 → 依赖能力包 → 数据/训练 → 评测 → 端侧导出”跑成一个可定制、可扩展的工作流。
> 基座：**TrainBench（Apache-2.0）+ ms-swift 5（Apache-2.0）**；自研三个薄模块：**Advisor（推荐器）**、**Packs（依赖能力包）**、**Edge Export（导出/部署，后续扩展）**。
> 完整设计与操作步骤：`../../02-实战手册/14-Ubuntu单用户训练工作台设计与实施.md`；方案背景：`../../01-调研资料/12-Ubuntu单用户可定制训练工作台方案.md`。

---

## 1. 这个启动工程包含什么

```text
ubuntu-workbench/
├─ advisor/                     # 自研 Advisor：需求→模型/硬件/依赖推荐
│  ├─ recommender.py            # 确定性规则 + 版本化知识库；可离线运行
│  ├─ app.py                    # FastAPI：/health、/api/kb/summary、/api/models、/api/validate、/api/recommend
│  ├─ static/index.html         # 最小可视化演示页（生产 UI 集成进 TrainBench）
│  ├─ kb/                       # models / hardware / licenses / recipes（2026-12-30 快照）
│  └─ tests/                    # 单元测试
├─ packs/                       # 依赖“能力包”
│  ├─ packctl.py                # list / plan / status / install / uninstall；默认 dry-run
│  ├─ tests/                    # packctl 单测
│  └─ manifests/                # core、advisor、train-cuda、train-client、infer-*、eval、export-gguf、edge-*
├─ data/identity_eval.jsonl     # 身份/OOD/领域 A/B 评测集
├─ scripts/                     # Ubuntu 操作脚本
│  ├─ check_ubuntu.sh           # 只读环境体检
│  ├─ install_prereqs.sh        # 基础 apt 依赖（可选 Docker）
│  ├─ install_trainbench.sh     # 安装 Node + TrainBench（npm 或源码）
│  ├─ start_advisor.sh          # 启动 Advisor
│  ├─ start_trainbench.sh       # 启动 TrainBench（自动选 train-cuda/train-client venv）
│  ├─ smoke_test.sh             # 冒烟测试（Advisor + packctl + 可选 TrainBench）
│  ├─ install_systemd.sh        # 安装/启用 systemd --user 单元
│  ├─ kaggle/                   # Kaggle 2×T4 + Cloudflare：bootstrap/healthcheck/verify_adapter/check_access/export_artifacts 等
│  └─ systemd/                  # edge-advisor.service、edge-trainbench.service
├─ docker/                      # 可选：Advisor 容器 + TrainBench GPU 说明
├─ examples/                    # requirement JSON 示例（工业售后/OCR/语音）
└─ README.md
```

**边界**：单用户、单机、无多租户/RBAC/配额；Advisor 只做推荐与估算，不替代真机压测；TrainBench/ms-swift 的训练/导出能力由上游提供，本工程只做编排与扩展点。

---

## 2. 已实现的自研模块

### 2.1 Advisor：需求驱动的选型推荐

输入一份 `requirement.json`，输出：

- **Top 3 base 模型**：分数、许可证、参数量、模态、建议量化/上下文/内存估算、理由与风险；
- **训练计划**：后端 `ms-swift`、方法 `lora_bf16`、本机是否可训、建议 GPU、2k 样本粗估 GPU 小时；
- **依赖计划**：必装/可选能力包、下载大小估算；
- **数据/评测计划**：各任务指标与建议样本量；
- **硬件建议**：训练机 vs 目标设备、升级/云 GPU 选项；
- **语音外挂**：音频输入时提示 ASR 组件，语音输出时提示 TTS 组件。

规则要点（详细见主设计文档）：

- 硬过滤：输入/输出模态、任务重叠、许可证（商用/严格模式/allowlist）、目标最小内存；
- 打分权重：任务覆盖 0.30、质量档位 0.25、特性 0.15、目标适配 0.10、许可证 0.10、训练可行性 0.10；
- 量化：优先 Q8_0，放不下用 Q4_K_M；为 OS/运行时预留 2.5GB；仍放不下则缩小上下文并标 `tight`；
- 训练可行性只影响分数并给 warning，不硬过滤；无 GPU 且不允许云 GPU 时仍给候选 + 明确警告；
- 许可证：`commercial=true` 排除非商用；`strict_license=true` 排除条件许可；`license_allow` 非空按列表过滤。

**已验证的典型结果**（Windows Python 3.11；知识库 2026-12-30）：

| 场景 | Top1 | 说明 |
| --- | --- | --- |
| 工业售后、8GB 迷你主机、RTX 4060 Ti 16GB、商用、图/文 | Qwen3.5-4B（Q4_K_M，8192 ctx，约 4.05GB） | 满足 8GB 目标，bf16 LoRA 本机可训 |
| 16GB 目标、RTX 4090 24GB | Qwen3.5-9B（Q8_0，16384 ctx） | 本机可训，目标端放得下 |
| 4GB 目标、RTX 3060 12GB | Qwen3.5-0.8B（Q8_0，4096 ctx） | 4GB 档只有极小模型 |
| 24GB 目标、A100 80GB | Qwen3.8-27B / Qwen3.5-27B（Q4_K_M，32768 ctx） | 27B 档；35B-A3B 在 24GB 标 tight |
| OCR + JSON 抽取、8GB 目标 | DeepSeek-OCR-2（Q8_0，8192 ctx） | 专用 OCR 模型 |
| 音频输入、16GB 目标 | Gemma 4 12B / E4B（音频理解） | 语音场景建议 ASR/TTS 外挂组件 |

> 这些是**规则推荐**，不是质量排名；上线前必须用领域金集和真机压测复核。

### 2.2 Packs：依赖能力包

不是让用户随意勾选 pip 包，而是提供**受测版本组合**：

| 包 | 用途 | 是否需 GPU | 估算大小 |
| --- | --- | --- | --- |
| `core` | Python 基础依赖 + 系统构建工具 | 否 | 0.1GB |
| `advisor` | FastAPI/uvicorn/PyYAML | 否 | 0.1GB |
| `train-cuda` | CUDA 版 torch + ms-swift/twinkle + 训练依赖 | 是 | 12GB |
| `train-kaggle` | Kaggle 双 T4：复用预装 CUDA torch（`--system-site-packages`）+ ms-swift/twinkle | 是 | 2GB |
| `train-client` | 远程训练客户端（无 CUDA） | 否 | 2GB |
| `infer-cuda` | vLLM GPU 推理 | 是 | 8GB |
| `infer-cpu` | llama-cpp-python CPU 推理 | 否 | 0.5GB |
| `eval` | datasets/evaluate/scikit-learn 等 | 否 | 0.5GB |
| `export-gguf` | llama.cpp 导出工具（手工构建）+ gguf | 否 | 2GB |
| `edge-rknn` | RK3588/RK3576 RKNN/RKLLM（手工） | 否 | 3GB |
| `edge-jetson` | Jetson TensorRT/ONNX（手工） | 否 | 3GB |
| `edge-litert` | LiteRT/AI Edge Torch | 否 | 2GB |

安全约定：

- `plan`/`list`/`status` 只读；`install` 默认 dry-run；真正安装必须 `--execute --yes`；
- 每个包独立 venv（`train-cuda`、`train-kaggle`、`train-client` 等），避免 torch/CUDA 污染；`train-kaggle` 用 `--system-site-packages` 复用 Kaggle 预装 CUDA torch；
- 外部仓库/边缘工具链不自动执行，只登记 `manual_steps`；
- 已安装的包默认跳过；需要重装加 `--reinstall`；
- 非 Ubuntu 默认拒绝安装（可 `--force` 但仅建议在测试环境）；
- marker 在 `$EDGE_WORKBENCH_HOME/packs/<id>.json`，可用 `status` 查看。

### 2.3 Edge Export：当前阶段

本启动工程已包含 `export-gguf` 能力包和手工导出步骤（llama.cpp 转换/量化），并给出 Ollama/llama.cpp 启动思路。**RKLLM/Jetson/LiteRT 只登记能力包与手工步骤，尚未提供一键转换脚本**；需要按目标硬件与官方仓库补充，并在真机验证。

### 2.4 Kaggle 双 T4 + Cloudflare

- T4 是 Turing 架构：**不支持原生 BF16 / FlashAttention-2**；训练用 `float16 + sdpa/eager`，推荐 `train-kaggle` 能力包；
- `train-kaggle` 清单 `2026-12-r4` 固定 twinkle/ms-swift 提交与 `qwen_vl_utils==0.0.14`、`deepspeed==0.20.4`、`torchao==0.18.0`，覆盖 Kaggle 系统预装的 torchao 0.10.0（PEFT 0.21.2 要求）；TrainBench 的「精度」字段要填 `float16`，留空会用 ms-swift 默认的 `bfloat16`；
- `bootstrap.sh` 固定 TrainBench `@modelscope/trainbench@0.0.1-dev1` 与 `cloudflared 2026.12.2`；Named Tunnel 启动后自动运行 `check_access.sh` 检查公网 Host 是否受 Cloudflare Access 保护；
- 会话结束前运行 `bash scripts/kaggle/export_artifacts.sh`，把 `state/trainbench/train`、`state/logs`、`state/packs` 打包到 `$EDGE_HOME/exports/*.tar.gz`（不含 venv），再上传 Kaggle Dataset / HF Hub；
- `bootstrap.sh` 会运行 `scripts/kaggle/patch_train_kaggle_runtime.sh`：确保 torchao 生效；给 twinkle 的 `set_grad_scaler` 加 `None` 兜底；在 FP16 + accelerate/DDP 时保留 PEFT 默认的 FP32 LoRA 参数；并禁用 accelerate `AcceleratedOptimizer` 内层 scaler（避免双 GradScaler 的 `Attempted step but _scale is None`）；
- 2×T4 是两张 16GB，无 NVLink；4B FP16 LoRA 可单卡，9B 需双卡 DeepSpeed/FSDP（Qwen3.5 不建议 QLoRA）；
- Kaggle 是临时 Notebook，不是 24/7 服务器；使用 `scripts/kaggle/` 的 `check_kaggle.sh`、`bootstrap.sh`、`start_all.sh`、`stop_all.sh`；
- Cloudflare 用 Tunnel（不是 Pages）：Quick Tunnel 临时、URL 会变；Named Tunnel + 自定义域名 + Access 才适合长期/安全访问；TrainBench 必须加 Access；
- 完整步骤见 [`02-实战手册/15-Kaggle双T4开发与Cloudflare发布.md`](../../02-实战手册/15-Kaggle双T4开发与Cloudflare发布.md)。

### 2.5 一键验证与健康检查

```bash
# 1) 可选：准备领域 held-out gold（curated gold + prepared/test，可加 --include-val）
python3 scripts/kaggle/prepare_domain_eval.py --out-dir "$STATE_DIR/datasets/domain"

# 2) A/B 验证：自动定位 adapter，跑基座/LoRA 的 transformers infer，生成身份+领域报告
bash scripts/kaggle/verify_adapter.sh

# 3) 服务/补丁/Access/adapter 健康检查
bash scripts/kaggle/healthcheck.sh --skip-tunnel
```

- `verify_adapter.sh` 默认找最新 `adapter_config.json`，支持 `--adapter`、`--skip-base`、`--strict`、`--dry-run`；输出在 `$STATE_DIR/verify/<时间戳>/`。
- 身份评测集：`data/identity_eval.jsonl`（identity / ood / domain 三类）；领域评测：`eval_domain.py`（复用 `eval_openai.py` 的 must_include/keywords/JSON 指标）。
- `export_artifacts.sh` 现在会生成 `provenance.json`（git、manifest、包版本、adapter sha256、训练参数白名单）并打进导出包。
- `.github/workflows/ci.yml` 运行 QA、工程/Advisor/packctl 单测、脚本语法和 pack plan。

---

## 3. 快速开始（Ubuntu 单机）

### 0. 准备目录

建议把本目录复制到 `~/edge-workbench/ubuntu-workbench`（脚本与 systemd 单元默认这个路径）：

```bash
mkdir -p ~/edge-workbench
cp -a /path/to/ubuntu-workbench ~/edge-workbench/ubuntu-workbench
cd ~/edge-workbench/ubuntu-workbench
```

> 也可以直接在当前目录运行；`EDGE_HOME` 默认 `~/edge-workbench`，状态/venv 会放在 `~/edge-workbench/state`。只有 `install_systemd.sh` 固定使用 `~/edge-workbench/ubuntu-workbench`。

### 1. 环境体检

```bash
bash scripts/check_ubuntu.sh
```

失败项先修复；无 GPU 只是警告，可走 CPU 小模型或云 GPU 路线。

### 2. 安装基础系统依赖

```bash
bash scripts/install_prereqs.sh
# 可选 Docker：
# bash scripts/install_prereqs.sh --with-docker
```

**NVIDIA 驱动不会被自动安装**：用 Ubuntu 附加驱动或 NVIDIA 官方文档装好，重启后确认 `nvidia-smi`。

### 3. 预检能力包

```bash
# 无 GPU / 只先跑 Advisor：
python3 packs/packctl.py plan --packs core,advisor

# 本机 GPU 训练：
python3 packs/packctl.py plan --packs core,advisor,train-cuda

# 仅远程训练（无本机 GPU）：
python3 packs/packctl.py plan --packs core,advisor,train-client
```

先看输出里的 GPU、磁盘、venv 路径和手工步骤，再安装。

### 4. 安装能力包

```bash
# 轻量（Advisor 可运行；本机无 GPU 也能装）：
python3 packs/packctl.py install --packs core,advisor --execute --yes

# GPU 训练机（会下载 CUDA 版 torch，数 GB）：
python3 packs/packctl.py install --packs core,advisor,train-cuda --execute --yes

# 或仅远程训练客户端：
python3 packs/packctl.py install --packs core,advisor,train-client --execute --yes
```

`core` 的 apt 依赖需要 sudo；`install_prereqs.sh` 已装好基础包，若重复安装可用 `--skip-apt`。若系统缺 `python3-venv`，先 `sudo apt-get install -y python3-venv`（packctl 会尝试 `virtualenv` 兜底并给出提示）。

### 5. 启动 Advisor（建议先做）

```bash
bash scripts/start_advisor.sh
# 浏览器/curl：http://127.0.0.1:8765
curl http://127.0.0.1:8765/health
```

演示页在 `http://127.0.0.1:8765/`；API 文档在 `/docs`。

### 6. 安装并启动 TrainBench

```bash
# 安装 Node 22（若缺）+ TrainBench npm 包
bash scripts/install_trainbench.sh --mode npm

# 另一个终端启动
bash scripts/start_trainbench.sh --mode npm
```

- 启动脚本会自动选择 `train-cuda`（优先）或 `train-client` venv，并设置 `SWIFT_PYTHON`、`TRAINBENCH_HOME`、`USE_SWIFT_V5=1`。
- TrainBench 会先检查当前 Python 是否有 `ms-swift >= 5.0`；没有则拒绝启动，先修 `train-cuda/train-client` 包。
- 源码定制：`bash scripts/install_trainbench.sh --mode source`，再 `start_trainbench.sh --mode source`。
- **单用户安全**：默认只监听 `127.0.0.1`；远程用 SSH 隧道：
  `ssh -L 3000:127.0.0.1:3000 -L 8765:127.0.0.1:8765 user@ubuntu-host`

### 7. 冒烟测试

```bash
bash scripts/smoke_test.sh
```

会跑：Python 编译、Advisor 单元测试、`packctl plan`、Advisor 临时启动 + `/health` + `/api/recommend`、可选 TrainBench 检查。

### 8. 开机自启（可选）

```bash
bash scripts/install_systemd.sh
systemctl --user start edge-advisor edge-trainbench
systemctl --user status edge-advisor edge-trainbench
journalctl --user -u edge-advisor -f
loginctl enable-linger "$USER"   # 未登录时也运行
```

> 单元固定指向 `~/edge-workbench/ubuntu-workbench`；自定义 `EDGE_HOME` 需手工改单元。TrainBench 单元默认 `--mode npm`，源码模式请改 `ExecStart`。

---

## 4. 手动调用 API 示例

```bash
curl -s http://127.0.0.1:8765/health | jq
curl -s http://127.0.0.1:8765/api/kb/summary | jq '.counts'
curl -s -X POST http://127.0.0.1:8765/api/validate \
  -H 'Content-Type: application/json' \
  --data-binary @examples/requirement_compressor.json | jq
curl -s -X POST http://127.0.0.1:8765/api/recommend \
  -H 'Content-Type: application/json' \
  --data-binary @examples/requirement_compressor.json \
  | jq '{top: .recommended[0].name, quant: .recommended[0].suggested.quant, warnings: .feasibility_warnings, deps: .dependency_plan}'
```

接口：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/health` | 服务/知识库版本 |
| GET | `/api/kb/summary` | 知识库统计、任务、许可证 |
| GET | `/api/models?task=qa&input=text&commercial=true` | 模型列表/过滤 |
| POST | `/api/validate` | 校验 requirement |
| POST | `/api/recommend` | 推荐；非法输入 400 |

---

## 5. 测试与已验证边界

### 已在当前环境验证

- Advisor 单元测试 22 项（Windows Python 3.11 + WSL Ubuntu 24.04 Python 3.12 均通过）；YAML 知识库加载；
- 推荐结果：工业售后 8GB Top1 Qwen3.5-4B；16GB Top1 Qwen3.5-9B；4GB Top1 Qwen3.5-0.8B；24GB 27B 档；OCR Top1 DeepSeek-OCR-2；严格许可证排除 LFM；无 GPU 给警告而非空结果；
- `packctl list/plan` 在 Windows 与 WSL Ubuntu 24.04 上可运行；能力包清单 YAML 可加载；WSL 中 `core`+`advisor` 通过 virtualenv 兜底安装成功（无 sudo/ensurepip）；
- Ubuntu 24.04（WSL2，无 GPU）`scripts/check_ubuntu.sh` 通过（仅 GPU/Node/Docker 警告）；
- Shell 脚本 `bash -n` 语法检查通过；
- Advisor FastAPI 在 Windows TestClient 与 WSL Ubuntu 的 `/health`、`/api/recommend` 均已验证；WSL `smoke_test.sh` 通过 5 项、失败 0（TrainBench 未运行仅警告）。
- `03-示例工程` 测试 21 项（Windows 下运行时补丁测试跳过 1 项，Linux/CI 全跑）；packctl 5 项；CI workflow 已添加；
- `eval_identity.py` / `eval_domain.py` / `prepare_domain_eval.py` / `healthcheck.sh` 已用 mock 数据/假 venv/本地 HTTP stub 验证；`verify_adapter.sh --dry-run` 通过。

### 尚未验证（必须明确）

- **本机 GPU 训练**：`train-cuda` 的 CUDA wheel、ms-swift 5 安装、Qwen3.5-4B LoRA 实跑，未在 GPU 机器执行；
- **Kaggle 2×T4**：`check_kaggle.sh`、core/advisor/train-kaggle 安装、Advisor 8765 与 TrainBench 3000 启动已由用户跑通（twinkle `b7262bb` / ms-swift `e3d7b81`）；TrainBench 页面与 Named Tunnel `workbench.wnf.asia` 已跑通；bootstrap r4 已固定版本并安装 torchao 0.18.0；`hf://Qwen/Qwen3.5-2B-Base` 已从 HF 成功下载；Qwen3.5-2B-Base FP16 LoRA 训练已跑通（162 步，final loss≈0.82–0.90，约 2 分 17 秒，1.2 steps/s）；A/B 验证通过（身份 yaxon/HRX 学会、空压机问答保持连贯；1 条 OOD“一句话介绍自己”仍答 Hugging Face）；4B FP16+SDPA 训练、双卡 9B、GGUF 导出未验证；
- **Cloudflare Tunnel/Access**：Named Tunnel 已在 Kaggle 出站网络验证；⚠️ Access 未配置，`check_access.sh` 对 `workbench.wnf.asia` 返回 HTTP 200，当前公网可直接访问 TrainBench，应优先配置 Access；Quick Tunnel 端到端未确认；
- **TrainBench**：Kaggle 上 Node/TrainBench 安装、启动、页面与训练任务已跑通；导出/部署页面尚未验证；
- **systemd 单元**：未在真实登录会话中 `enable --start`；
- **Docker 构建**：Advisor Dockerfile/Compose 未实际构建；TrainBench GPU Docker 方案仅为文档；
- **边缘包**：RKLLM/Jetson/LiteRT 仅登记，未安装/未转换/未真机验证；
- **性能/质量**：Advisor 的内存/量化/GPU 小时是估算，不是实测；推荐结果不是质量排名；
- 价格、版本、许可证为 **2026-12-30 快照**，上线前复核。

### 下一步建议

1. 在有 NVIDIA GPU 的 Ubuntu 机器上按主设计文档“第 8 章 操作步骤”跑通：`check → install_prereqs → packctl train-cuda → install_trainbench → 4B LoRA → eval → GGUF → llama.cpp`；
2. 用 100–300 条领域金集校准 Advisor 的 quality/target 权重；
3. 再补 Edge Export 的真实转换脚本与目标设备 profile；
4. 评估是否 fork TrainBench 做前端页面集成（推荐器表单/推荐卡片/能力包页面），保持 Apache-2.0 LICENSE/NOTICE。

---

## 6. 知识库维护

- 模型/硬件/许可证/任务分别在 `advisor/kb/models.yaml`、`hardware.yaml`、`licenses.yaml`、`recipes.yaml`；
- 每个模型至少有：`id/name/family/params_b/active_params_b/input_modalities/output_modalities/context_tokens/license_id/tasks/features/quality_tier/quant_sizes_gb{Q4_K_M,Q8_0}/mmproj_gb/kv_kib_per_token/training{lora_bf16_vram_gb,full_ft_vram_gb,qlora_recommended,train_gpu_hours_2k}/target_min_ram_gb/runtimes/notes/sources`；
- 修改后运行：
  ```bash
  python3 -m unittest discover -s advisor/tests -v
  ```
- 许可证字段：`commercial: true|conditional|false`；条件许可在 `strict_license=true` 时被排除；`license_allow` 是额外白名单；
- 硬件字段：`training_gpus[].vram_gb`、`target_devices[].ram_gb/vram_gb` 仅用于展示/建议，实际推荐以 requirement 中的数值为准。

---

## 7. 许可与合规

- 本启动工程代码可按 Apache-2.0 使用/修改/分发（与基座一致）；上游 TrainBench、ms-swift、LLaMA-Factory、llama.cpp 等保留各自 LICENSE/NOTICE；
- **Unsloth Studio 的 UI 是 AGPL-3.0**，本工程不复制其代码；仅作参考或独立工具；
- 模型许可证以 `advisor/kb/licenses.yaml` 为快照，商用/严格模式必须复核官方原文；本文不构成法律意见；
- 训练数据、教师 API 输出、模型权重分别登记许可与来源，避免把非商用/条件许可数据混入商用链路。
