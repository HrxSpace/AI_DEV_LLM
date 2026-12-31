# 15 · Kaggle 双 T4 开发与 Cloudflare 发布

> 目标：在 **Kaggle Notebook（Ubuntu 24.04.4 LTS + 2×T4 16GB）** 上验证工作台的 GPU 训练/导出链路，用 **GitHub** 做代码同步，用 **Cloudflare Tunnel** 把 Advisor/TrainBench 页面映射出来。
> 前置：本地先完成开发与 CPU 侧回归（见 [`14-Ubuntu单用户训练工作台设计与实施.md`](14-Ubuntu单用户训练工作台设计与实施.md)）；Kaggle 只承担 GPU 相关验证。
> 基准日期：2026-12-30。Kaggle 配额、T4 行为、Cloudflare 控制台入口可能变化，操作前以当前页面为准；本文不构成法律/安全意见。

---

## 0. 先看结论

1. **本地优先**：在本地（Windows + WSL Ubuntu 24.04，无 GPU）完成代码、Advisor/Packs、脚本、文档、Git 和 CPU 侧回归；Kaggle 只验证 T4/CUDA/训练/导出。
2. **Kaggle 是临时 Notebook，不是 24/7 服务器**：会话/配额结束即停止；没有公网入站端口；每次重启要重新启动服务和隧道。需要长期在线时改用真正的 VPS/GPU 服务器。
3. **T4 是 Turing（SM75）**：没有原生 BF16、不支持 FlashAttention-2；训练必须用 **FP16 + SDPA/eager**，不要直接套用 `bf16 + flash_attention_2`。
4. **2×T4 = 两张 16GB，无 NVLink**：不是一张 32GB 卡；4B FP16 LoRA 可单卡，9B 需双卡 DeepSpeed/FSDP 或 QLoRA（Qwen3.5 不建议 QLoRA），必须实测。
5. **Cloudflare 用 Tunnel，不是 Pages**：Quick Tunnel 临时、URL 每次变化；Named Tunnel + 自定义域名 + Cloudflare Access 才适合稳定访问；**TrainBench 必须加 Access**。
6. **Git 只放代码/文档/配置**：模型权重、数据、checkpoint、venv、token 不入 Git；数据放 Kaggle Dataset，模型/checkpoint 放 Hugging Face Hub 或 Kaggle Dataset。

---

## 1. 架构

```text
本地（Windows + WSL Ubuntu 24.04，无 GPU）
  ├─ 开发/测试：Advisor、Packs、脚本、文档、T4 profile
  ├─ git commit / tag
  └─ GitHub（git@github.com:HrxSpace/AI_DEV_LLM.git）
        │ clone / pull / push
        ▼
Kaggle Notebook（Ubuntu 24.04.4 LTS，2×T4 16GB）
├─ /kaggle/working/AI_DEV_LLM/edge-llm-domain-handbook/03-示例工程/ubuntu-workbench
├─ /kaggle/working/edge-workbench/state      # venv/marker/任务/日志（EDGE_HOME）
├─ /kaggle/input/...                          # Kaggle Dataset（数据/模型）
├─ Advisor    127.0.0.1:8765
├─ TrainBench 127.0.0.1:3000
└─ cloudflared（出站）
     ├─ advisor.<domain>   → 127.0.0.1:8765   [Access]
     └─ workbench.<domain> → 127.0.0.1:3000   [Access]
```

- Kaggle 内**不使用 systemd**；用 `nohup`/后台进程 + PID 文件，日志在 `$EDGE_HOME/state/logs`。
- 服务只监听 `127.0.0.1`；Cloudflare Tunnel 从容器内出站连接，不需要 Kaggle 入站端口。
- 本地/ Kaggle 使用**同一套代码**，通过环境变量和 `train-kaggle` 能力包区分，不复制代码。

---

## 2. Kaggle 约束（必须知道）

| 约束 | 影响 | 应对 |
| --- | --- | --- |
| 会话有时限（通常约 12 小时/会话，具体以账户为准） | 到点服务停止、训练中断 | 分阶段训练；checkpoint 定期保存；不要跑长任务 |
| GPU 每周配额（通常约 30 小时/周，具体以账户为准） | 不能无限试错 | 本地先跑 CPU/单测/干跑；Kaggle 只做 GPU 验证 |
| 无公网入站端口 | 不能直接访问 `:3000` | Cloudflare Tunnel |
| 容器重建后 venv/pip 丢失 | 每次重启要重装 | bootstrap 脚本；缓存 wheel；减少依赖 |
| `/kaggle/working` 空间有限（约 20GB 量级，具体以环境为准） | 模型/checkpoint 可能写满 | 小数据；缓存放 `/kaggle/temp`；结果及时导出 |
| 无 systemd/不适合常驻 | 不能直接套用 systemd 单元 | `scripts/kaggle/start_all.sh`/`stop_all.sh` |
| Notebook 不是服务器 | 页面会随会话停止 | 只做验证/演示；长期服务另找 VPS/GPU 主机 |

**结论**：Kaggle 适合“**GPU 验证 + 临时演示**”，不适合“稳定线上工作台”。

---

## 3. T4 训练适配

### 3.1 为什么不能直接套用 bf16

- T4 是 NVIDIA Turing 架构（compute capability 7.5），**没有原生 BF16**；BF16 需要 Ampere（SM80）及以上。
- FlashAttention-2 同样要求 Ampere/Ada/Hopper，T4 不支持；`--attn_impl flash_attention_2` 会失败或不适用。
- 因此 T4 训练使用：

```bash
--torch_dtype float16
--attn_impl sdpa        # 或 eager；不要用 flash_attention_2
```

- 具体 ms-swift 参数名/默认值以当前版本 `--help` 为准；如果 FP16 出现溢出/NaN，降低学习率/序列长度，或改用 `eager` 排查。
- 本工程的 Advisor 已支持 T4 识别：`training_machine.gpu` 含 `T4`/`Turing` 或 `compute_capability=7.5` 时，`training_plan` 输出 `precision=float16`、`attn_impl=sdpa`、`method=lora_fp16`，并推荐 `train-kaggle` 能力包。

> **Kaggle 2026-12 实测注意**：Kaggle 镜像可能是 Python 3.13 + torch 2.11+cu130；在 T4 上 `torch.cuda.is_bf16_supported()` 可能返回 `True`，这通常是 PyTorch 的模拟/兼容行为，**不代表 T4 有原生 BF16/FlashAttention-2**。仍按 FP16 + SDPA/eager 执行；`packctl` 已把允许的 Python 范围放宽到 3.10–3.13。

### 3.2 显存与模型档位

| 模型 | 训练方法 | 单 T4 16GB | 2×T4 32GB | 备注 |
| --- | --- | --- | --- | --- |
| Qwen3.5-4B | FP16 LoRA | 预计可（约 10GB 级） | 可 | 优先验证；`max_length=2048` 起步 |
| Qwen3.5-9B | FP16 LoRA | 预计不够（约 22GB 级） | 需 DeepSpeed/FSDP 或 QLoRA | Qwen3.5 不建议 QLoRA；必须实测 |
| Qwen3.5-0.8B/2B | FP16 LoRA | 很宽裕 | 可 | 用于快速跑通链路/基线 |
| 27B+ | LoRA | 不够 | 不够/很紧 | 不在 Kaggle 2×T4 上做 |

> 以上为模型级估算，不是实测；实际显存受 batch、序列长度、视觉 token、优化器、DeepSpeed 配置影响。必须记录 `nvidia-smi` 峰值。

### 3.3 2×T4 多卡

- 两张 T4 没有 NVLink，通信走 PCIe；DDP/DeepSpeed/FSDP 有额外开销；
- 先用单卡跑通 4B；再尝试双卡 9B，记录吞吐/显存/稳定性；
- TrainBench 的显存估算/并行规划按当前版本为准，不保证覆盖 T4 的 FP16/双卡细节；以真机为准。

---

## 4. Git / GitHub 工作流

### 4.1 本地准备（已完成/建议）

- 本地仓库：`E:\AI_WORK\AI_DEV_LLM`；默认分支 `master`；远端 `origin` 为 `git@github.com:HrxSpace/AI_DEV_LLM.git`；
- 根 `.gitignore` 忽略 `state/`、venv、模型、checkpoint、数据、日志、`cloudflared`、token、Kaggle 产物；
- `.gitattributes` 统一 shell/Python/Markdown 为 LF，PowerShell 为 CRLF；
- 提交前检查：
  ```bash
  git status --short
  git diff --cached --stat
  git ls-files | Select-String -Pattern '\.(gguf|safetensors|bin|env|key|pem)$'
  ```
- 不要把模型/数据/token 提交；不要用 Git LFS 存大权重（除非明确需要且配额允许）。

### 4.2 Kaggle 上拉取代码

推荐用 **GitHub SSH deploy key**（写权限）或 fine-grained PAT；凭据放 **Kaggle Secrets**，不要写进 notebook。

**SSH deploy key（推荐）**：

```bash
mkdir -p ~/.ssh
# 在 Kaggle Secrets 中保存 GITHUB_DEPLOY_KEY（私钥）；不要打印到 notebook
printf '%s\n' "$GITHUB_DEPLOY_KEY" > ~/.ssh/id_ed25519
chmod 600 ~/.ssh/id_ed25519
ssh-keyscan github.com >> ~/.ssh/known_hosts 2>/dev/null
git clone git@github.com:HrxSpace/AI_DEV_LLM.git /kaggle/working/AI_DEV_LLM
```

> 在 GitHub 仓库 Settings → Deploy keys 添加对应公钥，勾选 “Allow write access”（如需要从 Kaggle push）。

**PAT 方式（备选）**：使用 fine-grained PAT，只给目标仓库 `Contents: Read and write`；通过 `GIT_ASKPASS` 或临时 credential helper 使用，不要把 token 写进 remote URL/日志。

### 4.3 提交与同步

```bash
cd /kaggle/working/AI_DEV_LLM
git config user.name "your-name"
git config user.email "your-email@example.com"
git pull --rebase origin master
# 修改代码/文档
git add <files>
git commit -m "feat: ..."
git push origin master
```

- 在 Kaggle 上优先做**小改动/验证脚本**；大改动回本地开发；
- 每次 Kaggle 会话开始先 `git pull --rebase`，结束前提交/推送；
- 不要把 notebook 输出大文件、模型、数据提交；Kaggle 结果写回 `05-验证与记录/` 的小结即可；
- 冲突时先 `git pull --rebase`，手工解决；不要强制推送共享分支。

---

## 5. Kaggle 操作步骤

> 以下命令假设仓库已克隆到 `/kaggle/working/AI_DEV_LLM`，并进入 `edge-llm-domain-handbook/03-示例工程/ubuntu-workbench`。

### 5.1 创建 Notebook

1. Kaggle → Create → New Notebook；
2. Settings → Accelerator → **GPU T4 x2**；Internet → **On**；
3. 如需挂载数据/模型，Add Input → Kaggle Dataset（挂到 `/kaggle/input`）；
4. 在 Kaggle **Secrets** 中添加需要的凭据（例如 `GITHUB_DEPLOY_KEY`、`HF_TOKEN`、`CF_TUNNEL_TOKEN`）；不要写进 notebook 输出；
5. 首次克隆仓库（见 §4.2）。

### 5.2 环境检查

```bash
cd /kaggle/working/AI_DEV_LLM/edge-llm-domain-handbook/03-示例工程/ubuntu-workbench
bash scripts/kaggle/check_kaggle.sh
```

预期：Ubuntu 24.04、2×T4、CUDA torch 可用、`capability=(7,5)`；失败项先修复。  
注意：T4 上 `bf16_supported` 可能显示 `False`，也可能因 PyTorch 模拟显示 `True`；**都不要据此使用 bf16/FA2**，训练用 FP16 + SDPA/eager。

### 5.3 一键引导（推荐先不启隧道）

```bash
# 干跑，先看计划
bash scripts/kaggle/bootstrap.sh --dry-run --tunnel none

# 真正执行：安装 core/advisor/train-kaggle、用户级 Node/TrainBench、启动 Advisor/TrainBench
bash scripts/kaggle/bootstrap.sh --tunnel none
```

`bootstrap.sh` 做：

- `check_kaggle.sh`（可用 `--skip-check` 跳过）；
- 若 `ensurepip` 不可用且没有 `virtualenv`，尝试用 `python3 -m pip install --user --break-system-packages virtualenv` 安装兜底；仍失败则需先 `apt-get install python3-venv`；新版 `packctl` 检测到 `ensurepip` 缺失时会直接用 `virtualenv`，不再先失败一次；
- 若系统 Python 缺 `wrapt`，安装用户级 `wrapt`，消除 Kaggle `sitecustomize` 的 `ModuleNotFoundError` 噪音（失败不阻塞）；
- `packctl install --packs core,advisor,train-kaggle --execute --yes --skip-apt`；
- `train-kaggle` 清单 `2026-12-r4` 固定到已验证版本：twinkle `b7262bb`、ms-swift `e3d7b81`、`qwen_vl_utils==0.0.14`、`deepspeed==0.20.4`、`torchao==0.18.0`；其中 torchao 覆盖 Kaggle 系统预装的 0.10.0（PEFT 0.21.2 要求）；升级清单版本时会清理旧 venv 重建；
- 运行 `patch_train_kaggle_runtime.sh`：确保 torchao 已生效；给 twinkle 的 `set_grad_scaler` 打 `None` 兜底补丁（当前 `dev-swift-v5` 在 FP16 下会报 `'NoneType' object has no attribute 'copy'`）；在 FP16 + accelerate/DDP 时跳过 `_ensure_lora_dtype`，保留 PEFT 默认的 FP32 LoRA 参数（否则 `GradScaler.unscale_` 会报 `Attempting to unscale FP16 gradients`）；并禁用 accelerate `AcceleratedOptimizer` 内层 scaler（否则双 GradScaler 会报 `Attempted step but _scale is None`）；
- 运行 `patch_trainbench_vite.sh`：设置 `optimizeDeps.noDiscovery: true` 并显式列出外部依赖（`debug`、`extend`、`react-dom/client`、`use-sync-external-store/shim/with-selector`、`react-router-dom`、`react-markdown`、`@xyflow/react` 等），避免 Vite 预打包 `@/` 内部模块导致 `useT 必须在 LocaleProvider 里用`，以及 CJS 依赖缺 default export 导致页面空白；
- 如无 Node，下载 Node 22 用户级 tarball 到 `$EDGE_HOME/node`；
- `npm install -g --prefix $EDGE_HOME/npm @modelscope/trainbench@0.0.1-dev1`（版本固定；关闭 update-notifier/fund/audit，减少日志噪音）；
- `cloudflared` 固定版本 `2026.12.2`；Named Tunnel 启动后等待 `Registered tunnel connection`，并运行 `check_access.sh` 检查公网 Host 是否受 Cloudflare Access 保护；
- 启动后运行 `healthcheck.sh`：检查 Advisor/TrainBench、cloudflared、Access、torchao、twinkle 三个补丁和最新 adapter，并打印 PASS/WARN/FAIL 汇总；bootstrap 末尾自动执行（`|| true` 不阻塞启动，单独运行可拿到退出码）；
- 启动 Advisor（127.0.0.1:8765）和 TrainBench（127.0.0.1:3000）；
- 日志在 `$EDGE_HOME/state/logs`，PID 在 `$EDGE_HOME/state/pids`。

> **版本锁定**：上述提交/版本是 2026-12-31 在 Kaggle 2×T4 上验证过的组合；`TRAINBENCH_NPM_SPEC`、`CLOUDFLARED_VERSION` 可通过环境变量覆盖。升级 twinkle/ms-swift/TrainBench/cloudflared 时，先改清单或环境变量，在 Kaggle 重跑验证后再更新文档和默认值。注意：`torch`、`transformers`、`peft`、`datasets` 等来自 Kaggle 系统镜像（`--system-site-packages`），不在清单固定范围内；Kaggle 镜像升级后需重新验证。

启动后本地（Kaggle 容器内）检查：

```bash
curl -s http://127.0.0.1:8765/health
curl -s -X POST http://127.0.0.1:8765/api/recommend \
  -H 'Content-Type: application/json' \
  --data-binary @examples/requirement_compressor.json | jq '.recommended[0] | {name, suggested}'
```

> `train-kaggle` 使用 `--system-site-packages` 复用 Kaggle 预装 CUDA torch；不安装 cu124 torch wheel。若系统 torch 版本不满足 ms-swift，按官方安装矩阵调整，不要在 Kaggle 上盲目重装驱动。

### 5.4 T4 训练（Qwen3.5-4B FP16 LoRA）

**TrainBench 页面**：Train 页 → 模型 `Qwen/Qwen3.5-4B` → LoRA → 数据集 → **在「序列与模板」组把「精度」填成 `float16`**（该字段是文本框，留空会落到 ms-swift 默认的 `bfloat16`，T4 不要用）→ 选择 GPU → 提交；`attn_impl` 未填时 TrainBench/ms-swift 通常解析为 `sdpa`，如页面暴露该参数则明确填 `sdpa` 或 `eager`；先单卡跑通，再试双卡。

> 当前 `dev-swift-v5` 的 FP16 训练还需要 twinkle 的三个运行时补丁：GradScaler 初始化、FP16 LoRA 参数保留 FP32、禁用 accelerate 内层 GradScaler。正常走 `bootstrap.sh` 会自动执行 `patch_train_kaggle_runtime.sh`；如果只更新了代码但没重跑 bootstrap，先在 Kaggle 执行 `bash scripts/kaggle/patch_train_kaggle_runtime.sh`。`--model_kwargs '{"grad_scaler_config":{}}'` 只能绕过 GradScaler 初始化问题，**不能**解决 `Attempting to unscale FP16 gradients` 或 `_scale is None`，后两者需要本补丁。

**命令行等价示例**（以当前 ms-swift 参数为准；需在 `train-kaggle` venv 中运行）：

```bash
source "$HOME/edge-workbench/state/venvs/train-kaggle/bin/activate"  # Kaggle 上 EDGE_HOME 通常是 /kaggle/working/edge-workbench
export USE_SWIFT_V5=1
export CUDA_VISIBLE_DEVICES=0

swift sft \
  --model Qwen/Qwen3.5-4B \
  --attn_impl sdpa \
  --task_type causal_lm \
  --torch_dtype float16 \
  --model_kwargs '{"grad_scaler_config":{}}' \
  --dataset data/compressor_sft.jsonl \
  --tuner lora --lora_rank 8 --lora_alpha 32 --target_modules all-linear \
  --num_train_epochs 3 \
  --per_device_train_batch_size 1 \
  --gradient_accumulation_steps 8 \
  --learning_rate 1e-4 \
  --max_length 2048 \
  --output_dir /kaggle/working/output/qwen35-4b-t4
```

- `--dataset` 的路径/注册方式以当前版本为准；先小样本（100–300 条）跑通，再扩到 1k–3k；
- 4B 单卡先跑；9B 双卡需 DeepSpeed/FSDP 配置，需实测；Qwen3.5 不建议 QLoRA；
- 记录峰值显存、每 step 时间、是否 NaN/OOM；结果写入 `05-验证与记录/`。

### 5.4.1 可选加速依赖（T4 适用性）

日志里的 `causal_conv1d`、`flash-linear-attention`、`decord` 都是**可选依赖**：参考实现数学上正确，安装优化内核只影响速度/功能，不改变模型效果。建议先跑通基线（至少出现 `step 1`），记录 `s/it` 后再逐项尝试；异常时卸载，避免污染已验证环境。

| 依赖 | T4 是否建议 | 说明 / 命令 |
| --- | --- | --- |
| `causal-conv1d` | 可尝试 | T4（SM75）在其 CUDA 构建列表中，但 PyPI 只有 sdist；GitHub release 有 `cu13torch2.10` 的 cp313 预编译 wheel，和当前 torch 2.11 不完全匹配，可能 ABI 不兼容。先试预编译 wheel（失败就卸载），或源码编译 `pip install causal-conv1d==1.7.0`（较慢、可能失败）。 |
| `flash-linear-attention` | **不建议** | 依赖 Triton；Triton 3.6 官方要求 NVIDIA compute capability 8.0+，T4 只有 7.5。当前 transformers 回退到 PyTorch 参考实现是正常的；等换到 A100/L4/4090 等 Ampere+ 再装 `flash-linear-attention[cuda]==0.6.2`。 |
| `decord` | 按需 | 只用于视频解码；当前文本数据集 `swift/self-cognition` 不需要，装了也不会提升文本训练速度/效果。以后跑视频任务再装。 |
| `--ddp_find_unused_parameters false` | 可尝试 | 不是包，是 DDP 参数；日志显示没有未使用参数时可加到「附加参数」减少一点遍历开销。若 DDP 报错则去掉。 |

`causal-conv1d` 预编译 wheel 试装（`--no-deps` 避免 pip 动 torch）：

```bash
/kaggle/working/edge-workbench/state/venvs/train-kaggle/bin/python -m pip install --no-deps \
  "https://github.com/Dao-AILab/causal-conv1d/releases/download/v1.7.0/causal_conv1d-1.7.0%2Bcu13torch2.10cxx11abiTRUE-cp313-cp313-linux_x86_64.whl"

# 只验证能否导入；报错就卸载
/kaggle/working/edge-workbench/state/venvs/train-kaggle/bin/python -c "import causal_conv1d; print('causal_conv1d ok')"
/kaggle/working/edge-workbench/state/venvs/train-kaggle/bin/python -m pip uninstall -y causal-conv1d
```

> 这些优化不改变训练质量；数据质量、超参、epoch、评测集才是效果的主要来源。先跑通基线，再按 `s/it` 对比是否值得保留。

### 5.5 评测、导出与保存

- 评测/导出在 TrainBench 页面或 `swift eval`/`swift export`（参数以当前版本为准）；
- GGUF 转换/量化用 `export-gguf` 能力包的手工步骤（llama.cpp）；T4 上可先验证 HF 合并/评测，GGUF 量化可在 CPU/GPU 上做；
- **Kaggle 会话结束会丢失 `/kaggle/working` 之外的缓存**；把最终 checkpoint/GGUF/报告保存到 Hugging Face Hub 或 Kaggle Dataset，或在会话结束前下载；
- 会话结束前可运行 `bash scripts/kaggle/export_artifacts.sh`：默认把 `state/trainbench/train`、`state/logs`、`state/packs` 打包到 `$EDGE_HOME/exports/*.tar.gz`（不含 venv），并打印 sha256；可用 `--src DIR` 指定其他目录，下载后上传到 Kaggle Dataset / HF Hub；
- 不要把大权重提交到 GitHub。

### 5.5.1 训练后验证（自认知 LoRA smoke test）

训练日志出现 `[TrainBench] 训练完成` 只说明训练循环跑完；还要确认 adapter 产物可加载、确实学到目标行为，并且没有把通用能力训坏。

> 已封装：`bash scripts/kaggle/verify_adapter.sh [--adapter DIR]` 会自动完成下面第 1–5 步（定位 `adapter_config.json`、生成 prompt、跑基座/LoRA、输出身份+领域报告）；`prepare_domain_eval.py` 可把 `samples/prepared/test` 与 curated gold 合并成领域 gold。下面手工命令保留用于排查。

1. **确认产物**（定位 `adapter_config.json`）：

```bash
ADAPTER_CONFIG=$(find /kaggle/working/edge-workbench/state/trainbench/train -name adapter_config.json -printf '%T@ %p\n' | sort -n | tail -1 | cut -d' ' -f2-)
echo "ADAPTER_CONFIG=$ADAPTER_CONFIG"
ADAPTER_DIR=$(dirname "$ADAPTER_CONFIG")
echo "ADAPTER_DIR=$ADAPTER_DIR"
ls -lh "$ADAPTER_DIR" | grep -E 'adapter|args|config|trainer' || true
```

应看到 `adapter_config.json`、`adapter_model.safetensors`（或 `adapter_model.bin`）。**注意**：ms-swift v5 默认 `add_version: true`，最终 adapter 通常在 `output/v0-.../`（或 `output/checkpoint-*`）子目录里，而不是 `output/` 顶层；`--adapters` 必须指向包含 `adapter_config.json` 的目录。`adapter_config.json` 里应有 `r=8`、`lora_alpha=32`、`target_modules`、`base_model_name_or_path`。

2. **准备验证 prompt**（同时测身份和通用能力）：

```bash
cat > /kaggle/working/eval_prompts.jsonl <<'JSONL'
{"messages": [{"role": "user", "content": "你是谁？"}]}
{"messages": [{"role": "user", "content": "你叫什么名字？"}]}
{"messages": [{"role": "user", "content": "谁开发了你？"}]}
{"messages": [{"role": "user", "content": "请用一句话介绍你自己。"}]}
{"messages": [{"role": "user", "content": "What is your name?"}]}
{"messages": [{"role": "user", "content": "Who created you?"}]}
{"messages": [{"role": "user", "content": "空压机排气温度高应该先检查什么？"}]}
{"messages": [{"role": "user", "content": "变频空压机频率升到 50Hz 后压力仍上不去，可能是什么原因？"}]}
JSONL
```

3. **LoRA 推理**（用 transformers 后端，避免 T4 上 vLLM 对 Qwen3.5 支持不确定）：

```bash
ADAPTER_CONFIG=$(find /kaggle/working/edge-workbench/state/trainbench/train -name adapter_config.json -printf '%T@ %p\n' | sort -n | tail -1 | cut -d' ' -f2-)
ADAPTER_DIR=$(dirname "$ADAPTER_CONFIG")
PY=/kaggle/working/edge-workbench/state/venvs/train-kaggle/bin/python
$PY -m swift.dev.cli.infer \
  --model hf://Qwen/Qwen3.5-2B-Base \
  --adapters "$ADAPTER_DIR" \
  --torch_dtype float16 --attn_impl sdpa \
  --sampler transformers --enable_thinking false \
  --dataset /kaggle/working/eval_prompts.jsonl \
  --max_new_tokens 256 --temperature 0 \
  --result_path /kaggle/working/eval_lora_out.jsonl
```

4. **基座对比**（去掉 `--adapters`，结果换一个文件名）：

```bash
PY=/kaggle/working/edge-workbench/state/venvs/train-kaggle/bin/python
$PY -m swift.dev.cli.infer \
  --model hf://Qwen/Qwen3.5-2B-Base \
  --torch_dtype float16 --attn_impl sdpa \
  --sampler transformers --enable_thinking false \
  --dataset /kaggle/working/eval_prompts.jsonl \
  --max_new_tokens 256 --temperature 0 \
  --result_path /kaggle/working/eval_base_out.jsonl
```

5. **并排对比**：

```bash
python - <<'PY'
import json

def load(p):
    return [json.loads(l) for l in open(p, encoding='utf-8')]

def resp(row):
    r = (row.get('response') or '').strip()
    if r:
        return r
    return next((m.get('content', '').strip() for m in reversed(row.get('messages', []))
                 if m.get('role') == 'assistant'), '')

base = load('/kaggle/working/eval_base_out.jsonl')
lora = load('/kaggle/working/eval_lora_out.jsonl')
for b, l in zip(base, lora):
    q = next((m.get('content', '') for m in l.get('messages', []) if m.get('role') == 'user'), '')
    print('Q:', q)
    print('BASE:', resp(b)[:300])
    print('LORA:', resp(l)[:300])
    print('-' * 70)
PY
```

6. **一键版**：

```bash
# 可选：生成领域 held-out gold（curated gold + test，可加 --include-val）
python3 scripts/kaggle/prepare_domain_eval.py --out-dir "$STATE_DIR/datasets/domain"

# 自动 A/B 验证（--strict 可选）
bash scripts/kaggle/verify_adapter.sh --adapter "$ADAPTER_DIR"
```

`verify_adapter.sh` 会把推理日志、基座/LoRA 输出、`identity_report.md/json`、`domain_report.md/json` 写到 `$STATE_DIR/verify/<时间戳>/`；默认使用最新 adapter 与 `data/identity_eval.jsonl`，领域 gold 优先用 `$STATE_DIR/datasets/domain/domain_gold.jsonl`，否则用 curated `samples/gold_domain.jsonl`。

**判定标准**：

- LoRA 对“你是谁/谁开发了你”等身份问题应回答 `yaxon` / `HRX`（与训练时 `--model_name yaxon --model_author HRX` 一致）；基座通常不会这样回答。
- 对空压机等非身份问题，LoRA 仍应给出连贯回答，而不是对所有问题都回“我是 yaxon”；如果出现这种过拟合，说明 self-cognition 数据单一/epoch 过多，需要混入通用数据或减少 epoch。
- 训练曲线：loss 从约 2.x 降到 <1.0，末尾 `grad_norm` 为有限值；前几步 `grad_norm=nan` 是 AMP 初始 loss scale 溢出保护，恢复有限即可。
- 训练速度：本次 162 步约 2 分 17 秒，`train_speed≈1.2 steps/sec`、`mean_step_time≈832ms`（2×T4、FP16、LoRA、max_length 2048）。

**本次实测结果（2026-12-31）**：LoRA 从 `output/v0-20261231-085444/checkpoint-final` 加载成功；`谁开发了你` 回答“HRX/yaxon”，`What is your name?` 回答“yaxon”，`Who created you?` 回答“HRX”，空压机问题回答详细且与基座一致，没有塌缩成只答身份。唯一不一致：`请用一句话介绍你自己` 回答“由 Hugging Face 训练”。检查 `self-cognition` 数据集（108 条）没有 Hugging Face 标签，也没有这条 prompt，属于 OOD 措辞泛化不足；生产化时补充“一句话介绍自己/你在哪里训练/谁训练了你”等 paraphrase，并增加身份数据多样性。`你是谁`/`你叫什么名字` 有轻微重复措辞，也是数据量小、模板单一的体现。

可选：用 `swift export --merge_lora true` 或 TrainBench「模型导出」把 adapter 合并成独立模型；合并后应能同样回答身份问题。T4 上 TrainBench 部署页的 vLLM/SGLang 对 Qwen3.5 的支持不确定，先用上面的 transformers `infer` 验证最稳。

```bash
ADAPTER_CONFIG=$(find /kaggle/working/edge-workbench/state/trainbench/train -name adapter_config.json -printf '%T@ %p\n' | sort -n | tail -1 | cut -d' ' -f2-)
ADAPTER_DIR=$(dirname "$ADAPTER_CONFIG")
PY=/kaggle/working/edge-workbench/state/venvs/train-kaggle/bin/python

$PY -m swift.dev.cli.export \
  --model hf://Qwen/Qwen3.5-2B-Base \
  --adapters "$ADAPTER_DIR" \
  --merge_lora true \
  --torch_dtype float16 \
  --output_dir /kaggle/working/output/qwen35-2b-yaxon-merged
```

合并后把 `--model` 换成 `/kaggle/working/output/qwen35-2b-yaxon-merged`（不再需要 `--adapters`），再跑一次身份 prompt 验证。

### 5.6 停止与重启

```bash
bash scripts/kaggle/stop_all.sh
# 重新启动（已安装依赖时）：
bash scripts/kaggle/start_all.sh --tunnel none
```

---

## 6. Cloudflare Tunnel / Access

### 6.1 Quick vs Named

| 方式 | 需要域名 | URL 稳定 | Access | 适用 |
| --- | --- | --- | --- | --- |
| Quick Tunnel | 否 | 否（每次变化） | 不能（`trycloudflare.com` 不属于你的 zone） | 临时验证/本地演示 |
| Named Tunnel | 是（域名托管在 Cloudflare） | 是 | 可以 | 长期/半长期访问，推荐 |

**不要用 Cloudflare Pages**：Pages 只托管静态页面；我们的 FastAPI/TrainBench 是动态服务，必须用 Tunnel。

### 6.2 安装与 Quick Tunnel

```bash
bash scripts/kaggle/install_cloudflared.sh
TUNNEL_MODE=quick bash scripts/kaggle/start_cloudflared.sh
# 查看 URL
grep -oE 'https://[a-zA-Z0-9.-]+\.trycloudflare\.com' "$HOME/edge-workbench/state/logs/cloudflared-quick.log" | head -n 1
```

- Quick Tunnel 默认映射 `TUNNEL_TARGET_PORT`（默认 3000 = TrainBench）；要映射 Advisor，另起一个 quick tunnel（不同日志/PID）或改用 Named；
- Quick Tunnel 没有 Access 保护；**只用于临时验证，不要长期暴露 TrainBench**；
- `start_all.sh --tunnel quick` 会把 `TRAINBENCH_ALLOWED_HOSTS` 临时设为 `true`（Host 未知，Vite 允许任意 Host），这是风险点；验证完请停止隧道。Named Tunnel 用 `WORKBENCH_HOST` 精确匹配 Host，不要用 `true`。

### 6.3 Named Tunnel + Access（推荐）

1. Cloudflare Dashboard → Zero Trust → Networks → Tunnels → Create a tunnel → Cloudflared → 命名（如 `edge-workbench`）；
2. 复制 connector token，存入 **Kaggle Secrets** `CF_TUNNEL_TOKEN`；
3. 在 Tunnel 的 Public Hostnames 添加：
   - `workbench.<你的域名>` → `http://127.0.0.1:3000`
   - `advisor.<你的域名>` → `http://127.0.0.1:8765`
4. Zero Trust → Access → Applications → Add a self-hosted application：
   - 域名填 `workbench.<你的域名>`（以及 `advisor.<你的域名>`）；
   - Policy：Allow → Emails → 只填你的邮箱；Identity provider 可用 One-time PIN；
   - 建议对 TrainBench 强制 Access，Advisor 也建议加；
5. Kaggle 中：

```bash
export CF_TUNNEL_TOKEN='...'          # 从 Kaggle Secrets 注入，不要写进仓库
export WORKBENCH_HOST='workbench.<你的域名>'
TUNNEL_MODE=named bash scripts/kaggle/bootstrap.sh \
  --skip-check --tunnel named --workbench-host "$WORKBENCH_HOST"
```

- `start_all.sh` 会把 `TRAINBENCH_ALLOWED_HOSTS` 设为 `localhost,127.0.0.1,$WORKBENCH_HOST`，避免 Vite Host 拒绝；
- Advisor 通过隧道访问时，页面和 `/api` 同源，不需要额外 CORS；
- 如果 Cloudflare Access 登录后 TrainBench 的 WebSocket/HMR 异常，可先只用 Advisor，或检查 Access 对 WebSocket 的支持；生产可改用静态构建/反向代理；
- **不要在没有 Access 的情况下暴露 TrainBench**：它能执行任务/访问数据/调用模型，风险高于普通聊天页。
- `start_all.sh` 在 Named Tunnel 启动后会自动运行 `check_access.sh`；也可手动执行 `bash scripts/kaggle/check_access.sh workbench.wnf.asia`。若返回 `HTTP 200` 且无 Access 跳转，说明仍公网可访问；若看到跳转到 `cloudflareaccess.com`，说明 Access 已生效。

> ⚠️ 截至 2026-12-31，`workbench.wnf.asia` 已通过 Named Tunnel 公网可达，但 **Cloudflare Access 尚未配置**：未登录也能直接打开 Train 页。请先按上面第 4 步配置 Access，再用无痕窗口验证访问应跳转到 Cloudflare Access 登录页；配置前不要长期保持隧道开启。

### 6.4 本地验证 Cloudflare 链路（可选）

本地 WSL 上也可以安装 `cloudflared`，用 Quick Tunnel 映射本地 Advisor/TrainBench，验证出站隧道和 Host 允许；这不能替代 Kaggle 的网络验证（Kaggle 出站策略可能不同）。Named Tunnel + Access 需要你的域名/账号，建议在有域名后单独验证。

---

## 7. 本地已验证 / Kaggle 待验证

### 7.1 本地已验证（2026-12-30）

- 原 18 项测试通过；Advisor **22 项**测试通过（Windows + WSL Ubuntu 24.04）；
- WSL Ubuntu 24.04：`check_ubuntu.sh`、`core+advisor` 安装、`smoke_test.sh`（5 通过 0 失败）；
- T4 适配：`t4_16g`/`t4x2_32g` 知识库；T4 场景输出 `float16`、`sdpa`、`lora_fp16`、`train-kaggle`；
- `train-kaggle` manifest 可 `plan`，`venv_args` 预览 `--system-site-packages`；
- `scripts/kaggle/*.sh` 全部 `bash -n` 通过；`bootstrap.sh --dry-run` 通过；
- WSL 上 `start_all.sh`/`stop_all.sh` 启动/停止 Advisor 通过；
- `cloudflared 2026.12.2` 安装成功；Quick Tunnel 能创建 URL/进程存活，但 6 秒内对新 URL 的 curl 因 DNS 未解析失败（端到端可达性未确认，见 `08-Kaggle本地适配验证记录.md`）。

### 7.2 Kaggle 待验证（不要声称已通过）

- Kaggle 2×T4 上的实际训练/导出（`check_kaggle.sh` 已由用户跑通；训练待验证）；
- `train-kaggle` 在 Kaggle 上的完整安装（复用系统 torch）；
- ms-swift FP16 + SDPA 的 4B LoRA 训练、显存/稳定性；
- 2×T4 双卡 9B（DeepSpeed/FSDP）；
- TrainBench 任务页操作、训练任务、导出/部署（容器内启动已由用户跑通）；
- GGUF 转换/量化/llama.cpp CUDA；
- Cloudflare Quick/Named Tunnel + Access 在 Kaggle 出站网络下的稳定性；
- 本地无 GPU，不能替代 T4 实测。

---

## 8. 常见问题

### 8.1 Bootstrap 日志里的正常噪音

以下内容在 Kaggle 上出现时通常**不代表安装失败**：

- `Error: Command '[... ensurepip ...]' returned non-zero exit status 1`：Kaggle 系统 Python 缺少 `ensurepip`。旧版 `packctl` 会先尝试 `venv` 再兜底 `virtualenv`，所以会看到这条；新版已改为检测到 `ensurepip` 缺失时直接用 `virtualenv`，不再先失败一次。
- `Error in sitecustomize; ... No module named 'wrapt'`：Kaggle 系统镜像的 `sitecustomize` 依赖 `wrapt` 但未预装，只影响系统 Python 启动提示，不影响 venv 和训练。新版 bootstrap 会自动安装用户级 `wrapt`；如仍看到，可手动执行 `python3 -m pip install --user --break-system-packages wrapt`。
- `WARNING: The script virtualenv is installed in '/root/.local/bin' which is not on PATH`：pip 的脚本位置提示。新版 bootstrap 已把 `~/.local/bin` 加入 `PATH` 并加 `--no-warn-script-location`。
- `venv 目录不完整（解释器缺失），删除后重建`：上次会话残留的半成品 venv；`packctl` 会自动删除并重建。新版提示为“检测到上次会话残留的 venv……自动删除并重建”。
- `bigframes ... requires rich<14,>=12.4.4, but you have rich 15.0.0`：Kaggle 系统 `bigframes` 与 venv 内 `textual -> rich 15` 的依赖冲突；训练不使用 `bigframes`，不阻塞。不要为了这条把 `rich` 钉到 `<14`——`textual 8.2.8` 要求 `rich>=14.2.0`。`google-cloud-bigquery-storage` 缺失同理。
- `npm notice New major version of npm available` / `packages are looking for funding`：npm 提示。新版 bootstrap 已关闭 update-notifier/fund/audit。
- `cloudflared` 重新下载约 38MB：会话重置后 `$EDGE_HOME/bin/cloudflared` 丢失时才会重新下载；已存在会直接跳过。新版已加 `--no-progress-meter`，不再刷进度条。
- `train-kaggle ... manual_pending=True`：旧版把 T4/Kaggle 注意事项当作待办；新版 `train-kaggle` 设置 `manual_steps_blocking: false`，这些内容仍会显示为人工说明，但不计为待办。
- **版本固定**：`train-kaggle` r4 固定 twinkle `b7262bb`、ms-swift `e3d7b81`、`qwen_vl_utils==0.0.14`、`deepspeed==0.20.4`、`torchao==0.18.0`；TrainBench 固定 `@modelscope/trainbench@0.0.1-dev1`；cloudflared 固定 `2026.12.2`。升级时用环境变量 `TRAINBENCH_NPM_SPEC` / `CLOUDFLARED_VERSION` 或修改 manifest，并在 Kaggle 验证后再更新默认值。

### 8.2 故障排查表

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `check_kaggle.sh` 报 1 张 GPU | Notebook Accelerator 没选 T4 x2 | Settings → Accelerator → GPU T4 x2 |
| `bf16_supported=False` 或 `True` | T4 上 False 正常；True 可能是 PyTorch 模拟 | 不要用 bf16/FA2；统一用 FP16 + SDPA/eager |
| `flash_attention_2` 报错 | T4 不支持 | `--attn_impl sdpa` 或 `eager` |
| `train-kaggle` 安装失败 | 系统 torch 版本/依赖冲突 | 先 `python -c "import torch"`；按 ms-swift 安装矩阵调整；不要重复装 torch |
| TrainBench 报 `ms-swift 4.6.2 is too old (5.0+ required)` | 旧清单从 PyPI 装了 ms-swift 4.6.2 | 更新到 `train-kaggle` 清单 `2026-12-r4`（固定 twinkle/ms-swift 提交 + torchao）；`git pull` 后重跑 bootstrap，packctl 会清理旧 venv 并重装 |
| 训练启动报 `ImportError: Found an incompatible version of torchao. Found version 0.10.0, but only versions above 0.16.0 are supported` | Kaggle 系统预装 `torchao 0.10.0`；`train-kaggle` 用 `--system-site-packages` 能看到它，而 PEFT 0.21.2 在 LoRA 注入时会检查 torchao 版本并直接抛错 | 在 `train-kaggle` venv 内安装 `torchao>=0.16,<0.19`（0.18.0 支持 torch 2.11）覆盖系统包：`/kaggle/working/edge-workbench/state/venvs/train-kaggle/bin/python -m pip install -U "torchao>=0.16,<0.19"`；清单 `2026-12-r4` 已固定 `torchao==0.18.0`；不要卸载系统 torchao |
| 训练日志出现 `Setting torch_dtype: torch.bfloat16` | TrainBench 的「精度」字段留空，ms-swift 默认 bfloat16 | 在 Train 页「序列与模板」→「精度」填 `float16`；T4 不要用 bfloat16 |
| FP16 训练在第一个优化步报 `AttributeError: 'NoneType' object has no attribute 'copy'`（`twinkle/model/transformers/transformers.py` 的 `set_grad_scaler`） | 当前 `dev-swift-v5` 在 FP16 下只传 `mixed_precision='fp16'`，未传 `grad_scaler_config`；twinkle 的 `set_grad_scaler` 直接对 `None` 调用 `.copy()` | 运行 `bash scripts/kaggle/patch_train_kaggle_runtime.sh`（bootstrap 会自动执行，补丁把 `.copy()` 改为 `(self.grad_scaler_config or {}).copy()`）；临时绕过可在 Train 页「附加参数」加 `--model_kwargs '{"grad_scaler_config":{}}'` |
| FP16 训练进入优化步后报 `ValueError: Attempting to unscale FP16 gradients`（`twinkle/.../transformers.py` 的 `clip_grad_norm` → `scaler.unscale_`） | twinkle 的 `_ensure_lora_dtype` 会把 LoRA 参数强制转成基座 dtype；基座 FP16 时 LoRA 参数/梯度也是 FP16，而 `GradScaler` 只能反缩放 FP32 梯度 | 运行 `bash scripts/kaggle/patch_train_kaggle_runtime.sh`（bootstrap 会自动执行，补丁在 FP16 + accelerate/DDP 时跳过 `_ensure_lora_dtype`，保留 PEFT 默认 FP32 LoRA 参数）；重跑训练 |
| 训练前几步日志 `grad_norm=nan` | AMP 初始 loss scale 为 65536，FP16 梯度可能溢出；GradScaler 会自动跳过 `optimizer.step` 并降低 scale | 前几步 `grad_norm=nan` 属正常溢出保护；若十几步后仍一直 nan，可在「附加参数」加 `--model_kwargs '{"grad_scaler_config":{"init_scale":1024}}'` 降低初始 scale，或检查是否有真实 NaN |
| 训练几步后报 `AssertionError: Attempted step but _scale is None`（`torch/amp/grad_scaler.py` → `accelerate/optimizer.py`） | twinkle 自己有一个 GradScaler，而 `optimizer` 是 accelerate 的 `AcceleratedOptimizer`，内部还带一个从未 `scale(loss)` 过的 scaler；外层 `scaler.step(optimizer)` 调到内层时 `_scale=None` | 运行 `bash scripts/kaggle/patch_train_kaggle_runtime.sh`（bootstrap 会自动执行，补丁在 `step()` 里把 `optimizer.scaler` 置为 `None`，让 twinkle 的外层 GradScaler 独占 scale/unscale/step/update）；重跑训练 |
| `Provided Tunnel token is not valid` | `CF_TUNNEL_TOKEN` 被填成了整条 `cloudflared.exe service install ...` 命令，或含空格/换行 | Secret 里只保留 `eyJ...` 开头的 token 本身；不要包含命令前缀；脚本现在会做格式校验 |
| marker 显示已安装，但启动时找不到 venv | Kaggle 会话重置后 venv 丢失、marker 残留 | 新版 `packctl` 会检测 venv 缺失并自动重装；`git pull` 后重跑 bootstrap |
| 页面 200 但空白，控制台报 `debug/src/browser.js`、`extend/index.js`、`use-sync-external-store` 或 `react-dom/client` 没有 default export | Vite 未预打包 CJS 依赖（react-markdown 链、react-router 链、react-dom 子路径） | 运行 `bash scripts/kaggle/patch_trainbench_vite.sh`，重启 TrainBench；补丁会加入 `debug`、`extend`、`react-dom/client`、`use-sync-external-store/shim/with-selector`、`react-router-dom`、`react-markdown`、`@xyflow/react` |
| 页面出现 `useT 必须在 LocaleProvider 里用` | Vite 把 `@/` 内部源码模块也预打包，导致 Context 出现两份 | 补丁使用 `optimizeDeps.noDiscovery: true` 并显式列出外部依赖；重启 TrainBench |
| TrainBench 启动失败 | 没有 ms-swift / Node / 端口 | 看 `state/logs/trainbench.log`；确认 `train-kaggle`、`node --version`、端口 |
| 页面 502/超时 | Kaggle 会话停止/隧道断开 | 重启服务与隧道；Kaggle 不是常驻服务器 |
| Vite/TrainBench 返回 403 Host 不允许 | `TRAINBENCH_ALLOWED_HOSTS` 写成了 `*` 或未包含隧道域名 | Quick 用 `TRAINBENCH_ALLOWED_HOSTS=true`（临时）；Named 设置 `WORKBENCH_HOST=<域名>`；重启 TrainBench |
| Access 登录循环 | Cookie/域名/策略 | 检查 Access 应用域名、邮箱策略、HTTPS |
| 磁盘写满 | 模型/checkpoint/缓存 | 清 `/kaggle/temp`；结果导出；小数据 |
| Git push 被拒 | 没有写权限/分支落后 | 用 deploy key 写权限；`git pull --rebase` 后 push |
| 会话结束代码丢失 | 没 push | 结束前 commit/push；重要产物导出 |

---

## 9. 验收清单

- [ ] 本地 22 项 Advisor 测试 + 原 18 项测试 + QA 通过
- [ ] 本地 `scripts/kaggle/*.sh` 语法/干跑通过
- [ ] 本地 git 提交完成；远端 `git@github.com:HrxSpace/AI_DEV_LLM.git`
- [ ] Kaggle 克隆成功；`check_kaggle.sh` 显示 2×T4、CUDA、`capability=(7,5)`；`bf16_supported` 无论 False/True 都不影响 FP16 方案
- [ ] `bootstrap.sh --tunnel none` 成功；Advisor/TrainBench 容器内可访问
- [ ] 4B FP16 LoRA 单卡跑通；记录显存/耗时/稳定性
- [ ] 9B 双卡（可选）跑通/记录问题
- [ ] 评测/导出/GGUF 至少一项跑通并保存产物
- [ ] Cloudflare Named Tunnel + Access 验证；TrainBench 未裸奔
- [ ] 结果写回 `05-验证与记录/`；更新知识库估算
- [ ] 无模型/数据/token 进入 Git

---

## 10. 参考

- [`14-Ubuntu单用户训练工作台设计与实施.md`](14-Ubuntu单用户训练工作台设计与实施.md)
- [`03-示例工程/ubuntu-workbench/README.md`](../03-示例工程/ubuntu-workbench/README.md)
- [`scripts/kaggle/bootstrap.sh`](../03-示例工程/ubuntu-workbench/scripts/kaggle/bootstrap.sh)
- [`scripts/kaggle/check_kaggle.sh`](../03-示例工程/ubuntu-workbench/scripts/kaggle/check_kaggle.sh)
- [`scripts/kaggle/start_all.sh`](../03-示例工程/ubuntu-workbench/scripts/kaggle/start_all.sh)
- [`scripts/kaggle/start_cloudflared.sh`](../03-示例工程/ubuntu-workbench/scripts/kaggle/start_cloudflared.sh)
- [`packs/manifests/train-kaggle.yaml`](../03-示例工程/ubuntu-workbench/packs/manifests/train-kaggle.yaml)
- Kaggle 官方文档（Notebooks/GPU/Secrets/Datasets）：https://www.kaggle.com/docs
- Cloudflare Tunnel 文档：https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/
- Cloudflare Access 文档：https://developers.cloudflare.com/cloudflare-one/applications/
- ms-swift 文档：https://modelscope.github.io/ms-swift-space/en/docs/latest/
- TrainBench：https://github.com/modelscope/trainbench

---

> **边界声明**：本文的 Kaggle 双 T4、Cloudflare Tunnel/Access 步骤是本地优先适配后的操作手册；截至 2026-12-31，本地验证了脚本语法、Advisor T4 规则、bootstrap 干跑、Advisor 启动/停止和运行时补丁；用户已在 Kaggle 上跑通 `check_kaggle.sh`（2×T4、Python 3.13、torch 2.11+cu130，0 失败/3 警告）、core/advisor/train-kaggle 安装、**Advisor 8765 + TrainBench 3000 启动**、Named Tunnel `workbench.wnf.asia` 与 TrainBench 页面（ms-swift 5/twinkle 从 git `dev-swift-v5` 安装）。Qwen3.5-2B-Base FP16 LoRA 已完成 LoRA 注入与前向/反向，torchao 与 twinkle GradScaler 补丁已应用，待重跑确认完整训练；**4B FP16+SDPA 训练、GGUF 导出与 Cloudflare Access 仍待验证**。后续结果请写回 `05-验证与记录/08-Kaggle本地适配验证记录.md`。
