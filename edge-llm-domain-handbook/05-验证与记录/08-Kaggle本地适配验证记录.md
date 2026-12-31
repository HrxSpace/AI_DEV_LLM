# Kaggle 本地适配验证记录（T4 / Cloudflare / Git）

> 日期：2026-12-30（2026-12-31 更新）　|　对象：`03-示例工程/ubuntu-workbench` 的 Kaggle 本地优先适配
> 对应文档：`02-实战手册/15-Kaggle双T4开发与Cloudflare发布.md`
> 原则：只记录实际执行过的命令与结果；Kaggle `check_kaggle.sh`、Named Tunnel、TrainBench 页面已跑通；Qwen3.5-2B-Base FP16 LoRA 训练与 A/B 验证已通过（162 步，约 2 分 17 秒）；Cloudflare Access 未配置。

---

## 1. 环境

| 环境 | 配置 | 用途 |
| --- | --- | --- |
| Windows 11 + PowerShell 7 | Python 3.11.9；PyYAML/FastAPI/uvicorn | Advisor 测试、packctl plan、脚本静态检查 |
| WSL2 Ubuntu 24.04 LTS | x86_64；7.6GB RAM；无 GPU；用户级 pip/virtualenv；已装 cloudflared 2026.12.2 | 22 项 Advisor 测试、T4 规则、start_all/stop_all、cloudflared 安装/Quick Tunnel 部分验证 |
| Kaggle 2×T4 | Ubuntu 24.04.4；2×T4 15360MiB；Python 3.13.16；torch 2.11.0+cu130；31GiB RAM；20GB `/kaggle/working`；Node 已预装 | 用户执行 `check_kaggle.sh`：0 失败/3 警告；bootstrap/训练待执行 |

---

## 2. Advisor T4/Kaggle 适配

### 2.1 测试

```bash
cd 03-示例工程/ubuntu-workbench
python -m unittest discover -s advisor/tests -v
```

结果：**Ran 22 tests ... OK**（Windows Python 3.11.9；WSL Ubuntu 24.04 Python 3.12.3 同样 22 项通过）。

新增覆盖：

- `hardware.yaml` 含 `t4_16g`、`t4x2_32g`；
- T4/Kaggle requirement（`gpu: "2x NVIDIA Tesla T4 16GB"`、`vram_gb: 32`、`gpu_count: 2`）：
  - `training_plan.precision = float16`；
  - `training_plan.attn_impl = sdpa`；
  - `training_plan.method = lora_fp16`；
  - `dependency_plan.required` 含 `train-kaggle`、不含 `train-cuda`；
  - `feasibility_warnings` 含 T4/BF16 与 Kaggle 会话警告；
- 非 T4 仍为 `bfloat16` + `flash_attention_2` + `train-cuda`；
- T4 多卡校验：`vram_gb > 16` 且未填 `gpu_count` 时给 warning。

### 2.2 实际 T4 输出（节选）

```text
top Qwen3.5-4B Q4_K_M
training_plan:
  method=lora_fp16, precision=float16, attn_impl=sdpa, t4=True, kaggle=True
  suggested_gpu=Kaggle 2×T4（FP16 + SDPA；4B 可单卡，9B 需双卡/DeepSpeed）
dependency_plan.required: core, advisor, eval, export-gguf, train-kaggle
dependency_plan.optional: infer-cpu
feasibility_warnings:
  - 检测到 T4/Turing：不支持原生 BF16 与 FlashAttention-2；请使用 FP16 + SDPA/eager；2×T4 无 NVLink，9B 需双卡 DeepSpeed/FSDP，需实测。
  - Kaggle 为临时 Notebook：会话/配额结束即停止；请把代码放 GitHub、数据放 Kaggle Dataset/HF Hub，并把结果及时保存。
```

---

### 2.3 Kaggle 首次检查（用户执行，2026-12-30）

实际输出摘要：

```text
Ubuntu 24.04.4 LTS；内核 6.18.67+；用户 root；HOME /root
GPU 0/1：Tesla T4，15360 MiB，driver 580.178.04，compute capability 7.5
GPU 数量：2
python 3.13.16；torch 2.11.0+cu130；cuda_available True；device_count 2
capability0 (7, 5)；bf16_supported True
Mem 31Gi；/kaggle/working 20G；Node /tools/node/bin/node
cloudflared 未安装；/kaggle/temp 不存在
失败：0 | 警告：3
```

结论/处理：

- **Python 3.13**：原 `packctl` 只允许 3.10–3.12，会拒绝安装；已放宽到 3.10–3.13，并同步更新 manifest/检查脚本。
- **`bf16_supported=True`**：T4 为 Turing（capability 7.5），该值可能是 PyTorch 的模拟/兼容行为，不代表原生 BF16/FA2；仍用 **FP16 + SDPA/eager**。`check_kaggle.sh` 已改为按 compute capability 判断并提示。
- **cloudflared 未安装**：正常；使用 `bootstrap.sh --tunnel quick/named` 时会安装。
- **`/kaggle/temp` 不存在**：只是警告；缓存可放 `/kaggle/working` 或自行创建目录。
- **首次 `bootstrap.sh` 在 core venv 处失败**：Kaggle 镜像缺少 `ensurepip`，`python3 -m venv` 报 ensurepip 失败；`bootstrap.sh` 已增加自动安装用户级 `virtualenv` 的兜底（`pip install --user --break-system-packages virtualenv`），`packctl` 随后用 virtualenv 建 venv，并会自动删除/重建上次失败留下的半成品 venv；若 pip 也不可用，再 `apt-get install -y python3-venv`。
- **第二次 bootstrap 已安装 core/advisor/train-kaggle，但 TrainBench 启动失败**：`train-kaggle` 从 PyPI 装了 `ms-swift 4.6.2` 与 `twinkle 0.0.5`；TrainBench 要求 ms-swift 5.0+，日志：`ms-swift 4.6.2 is too old (5.0+ required)`。PyPI 目前只有 4.6.2；已改为从 GitHub `dev-swift-v5` 安装 `twinkle-kit`、`twinkle-client`、`ms-swift`（清单版本 `2026-12-r2`），并在 `packctl` 中加入“清单版本变化时清理旧 venv 重建”。
- **第三次 bootstrap（commit cac07ab）成功**：`train-kaggle` 从 git 安装 `twinkle-kit 1.0.0.dev0`、`twinkle-client 1.0.0.dev0`、`ms_swift 5.0.0.dev0`；Advisor 与 TrainBench 均启动成功（8765/3000）。pip 提示系统 `bigframes` 与 venv 内 `rich 15.0.0` 冲突，但 TrainBench 已正常启动，属非阻塞警告；如后续需要可 pin `rich<14`。
- **Quick Tunnel 访问返回 403**：TrainBench 的 `TRAINBENCH_ALLOWED_HOSTS` 不是 Vite 通配符，而是“客户端 IP 或 Host 名列表”；写成 `*` 不会匹配任何 Host。已改为 Quick Tunnel 使用 `TRAINBENCH_ALLOWED_HOSTS=true`（临时允许任意 Host），Named Tunnel 使用 `WORKBENCH_HOST` 精确域名；需要重启 TrainBench 生效。
- **页面 200 但空白**：浏览器控制台/动态 import 依次报 `debug/src/browser.js`、`extend/index.js`、`use-sync-external-store/shim/with-selector.js`、`react-dom/client.js` 没有 default export。根因是 react-markdown/react-router/react-dom 依赖链中的 CJS/子路径未被 Vite 预打包。补丁 `patch_trainbench_vite.sh` 已改为一次性确保 `debug`、`extend`、`react-dom/client`、`use-sync-external-store/shim/with-selector`、`react-router-dom`、`react-markdown`、`@xyflow/react` 都在 `optimizeDeps.include` 中；bootstrap 会自动应用，重启 TrainBench 生效。
- **`useT 必须在 LocaleProvider 里用`**：Vite 把 `@/hooks/...`、`@/i18n/...` 等内部源码模块也预打包，导致 `LocaleProvider` 与 `useT` 拿到两份 Context。补丁改为 `optimizeDeps.noDiscovery: true`，只显式预打包外部依赖，不再预打包 `@/` 内部模块。
- **`@lobehub/icons-static-svg` 无根入口**：把它显式加入 `optimizeDeps.include` 会导致 `Failed to resolve entry for package`；已从 include 列表移除，由源码按子路径解析。
- **会话重置后 marker 残留、venv 丢失**：`packctl` 原逻辑只看 marker 版本，会跳过安装；已改为同时检查 venv 是否存在，缺失时自动重装。
- **venv 目录还在但 `bin/python` 丢失**：`packctl` 进一步改为检查 venv 解释器是否可执行；目录存在但解释器缺失时会删除并重建。
- **半成品 venv 修复验证**：WSL 中用空 `venvs/core` + marker 模拟“目录存在、解释器缺失”，`packctl install --packs core --execute --yes --skip-apt --skip-pip` 成功删除并重建 venv（`bin/python` 可执行、marker 重写）。
- **共享 venv 的依赖补装**：`core` 重建后，`advisor` 共用同一 venv 但 marker 仍显示已安装；`packctl` 现在对 `core` 检查 `import yaml`、`advisor` 检查 `import fastapi`、训练包检查 `import swift`，关键依赖缺失时自动补装，并支持共享 venv 重建时连带重装。
- **`CF_TUNNEL_TOKEN` 无效**：用户把 Cloudflare 页面复制的整条 `cloudflared.exe service install ...` 命令贴进了 Secret；Secret 应只保留 `eyJ...` 开头的 token 本身。`start_cloudflared.sh` 已增加格式校验（`eyJ` 前缀、无空格/换行）。
- 用户遇到的 `bash: .../bootstrap.sh --dry-run --tunnel none: No such file or directory` 是 shell 引号问题：`bash "脚本路径 --参数"` 会把参数当文件名；应写成 `bash "脚本路径" --dry-run --tunnel none`，或用 `%%bash` + `cd` 后执行 `bash scripts/kaggle/bootstrap.sh --dry-run --tunnel none`。
- **Named Tunnel 与 TrainBench 页面已跑通（2026-12-31）**：`workbench.wnf.asia` 可访问；Vite 依赖预打包/`noDiscovery`/图标包修复后，TrainBench 页面正常渲染，训练任务可提交。Cloudflare Access 仍未配置，当前为公网可访问。
- **训练启动失败：torchao 版本冲突**：TrainBench 启动 Qwen3.5-2B-Base LoRA 时，模型（`sdpa`）与数据集 `swift/self-cognition`（108 条）均加载成功，但在 `get_peft_model` 阶段报 `ImportError: Found an incompatible version of torchao. Found version 0.10.0, but only versions above 0.16.0 are supported`。根因：Kaggle 系统预装 torchao 0.10.0，`train-kaggle` 以 `--system-site-packages` 复用它；PEFT 0.21.2 的 `is_torchao_available()` 对低于 0.16.0 的已安装版本直接抛错，而 `dispatch_torchao` 在每次 LoRA 注入时都会调用。处理：在 venv 内安装 `torchao>=0.16,<0.19`（PyPI 最新 0.18.0，纯 Python，支持 torch>=2.11；Kaggle torch 2.11.0+cu130 匹配），覆盖系统包而不卸载系统 torchao；清单版本升到 `2026-12-r3`。
- **T4 dtype 仍为 bfloat16**：同一训练日志显示 `Setting torch_dtype: torch.bfloat16`，因为 TrainBench「精度（torch_dtype）」字段留空，ms-swift 默认 bfloat16。T4 应填 `float16`；`attn_implementation` 已解析为 `sdpa`，无需修改。
- **torchao 修复后进入 FP16 训练，但卡在 GradScaler 初始化**：用户把「精度」改为 `float16` 后，LoRA 注入、前向/反向均已通过，第一个优化步在 `twinkle/model/transformers/transformers.py` 的 `set_grad_scaler` 报 `AttributeError: 'NoneType' object has no attribute 'copy'`。根因：当前 `dev-swift-v5` 的 `swift/dev/builder/model.py` 只传 `mixed_precision='fp16'`，未传 `grad_scaler_config`；twinkle 的 `set_grad_scaler` 默认参数为 `None`，却直接执行 `self.grad_scaler_config.copy()`。处理：新增 `scripts/kaggle/patch_train_kaggle_runtime.sh`，由 bootstrap 自动执行，把该行改为 `(self.grad_scaler_config or {}).copy()`；不改代码的临时绕过是在 TrainBench「附加参数」中加入 `--model_kwargs '{"grad_scaler_config":{}}'`。补丁逻辑已在本地用 twinkle 源文件验证（替换、幂等、`py_compile` 通过）。
- **FP16 训练进入优化步后报 `Attempting to unscale FP16 gradients`**：使用 `hf://Qwen/Qwen3.5-2B-Base` 后模型从 HF 25 秒下载完成（12 个文件），数据加载正常；第一个优化步在 `clip_grad_and_step` → `clip_grad_norm` → `scaler.unscale_(optimizer)` 报 `ValueError: Attempting to unscale FP16 gradients`。根因：twinkle 的 `_ensure_lora_dtype()` 会把所有 LoRA 参数强制转成基座 dtype；基座以 `--torch_dtype float16` 加载时 LoRA 参数/梯度也变成 FP16，而 PyTorch `GradScaler` 只能反缩放 FP32 梯度。处理：扩展 `patch_train_kaggle_runtime.sh`，在 `mixed_precision == 'fp16'` 且 `not strategy.owns_update_step()`（accelerate/DDP）时跳过 `_ensure_lora_dtype`，保留 PEFT 默认的 FP32 LoRA 参数（PEFT forward 会把输入 cast 到 adapter dtype，混合精度前向兼容）。补丁已用真实 twinkle 源文件验证（替换、幂等、`py_compile` 通过），并在 fake venv 中跑通完整补丁脚本（两次运行幂等）。
- **训练已进入 step 1/5/10，但出现双 GradScaler 冲突**：FP16 LoRA dtype 补丁后，日志出现 `step 1 loss=1.9457`、`step 5 loss=2.7486`、`step 10 loss=2.4459`，但 `grad_norm=nan`，随后在 `clip_grad_and_step` → `step` → `scaler.step(optimizer)` → `accelerate/optimizer.py:173 AcceleratedOptimizer.step` → 内层 `scaler.step` 报 `AssertionError: Attempted step but _scale is None`。根因：twinkle 自己有一个 GradScaler（负责 `scale(loss)`/`unscale_`/`update`），而 optimizer 被 accelerate 包成 `AcceleratedOptimizer`，内部还带一个从未 `scale(loss)` 过的 scaler；外层 `scaler.step(optimizer)` 调到内层时 `_scale=None`。前 10 步 `grad_norm=nan` 是 AMP 初始 loss scale 65536 导致 FP16 梯度溢出，GradScaler 自动跳过 `optimizer.step` 并降低 scale，属正常溢出保护。处理：再次扩展 `patch_train_kaggle_runtime.sh`，在 twinkle `step()` 调用 `scaler.step(optimizer, **kwargs)` 前把 `optimizer.scaler` 置为 `None`，让外层 GradScaler 独占 scale/unscale/step/update。补丁脚本已在 fake venv 中验证四个补丁全部应用且两次运行幂等。
- **FP16 LoRA 训练跑通（2026-12-31）**：禁用 accelerate 内层 scaler 后训练完整跑完 162 步，日志 `[TrainBench] 训练完成`；step 155 `loss=0.8226 grad_norm=7.84701`，step 160 `loss=0.8987 grad_norm=9.36171`，`train_speed=1.2012 steps/sec`，`mean_step_time=832.5ms`（约 2 分 17 秒）。`optimizer.step() has been overridden...`、`find_unused_parameters=True`、`causal_conv1d`/`flash-linear-attention`/`decord` 提示均为警告/性能提示，不阻塞。下一步按 §5.5.1 做基座 vs LoRA 的 A/B 推理验证（身份 + 通用能力），再决定是否合并导出。
- **A/B 推理首次失败：adapter 路径**：用 `--adapters .../train/<task>/output` 时报 `Can't find 'adapter_config.json'`；原因是 ms-swift v5 默认 `add_version: true`，最终 adapter 保存在 `output/v0-.../`（或 `output/checkpoint-*`）子目录，顶层 `output/` 没有 `adapter_config.json`。改用 `find .../state/trainbench/train -name adapter_config.json` 定位实际目录后重跑即可；推理引擎本身（transformers 后端、FP16、sdpa）已成功加载基座。
- **A/B 推理验证通过（2026-12-31）**：adapter 从 `.../output/v0-20261231-085444/checkpoint-final` 成功加载，8 条 prompt 全部生成（`eval_lora_out.jsonl`）。结果：
  - 身份：`谁开发了你` → “我是由HRX开发的，我的名字是yaxon”；`What is your name?` → “yaxon”；`Who created you?` → “HRX”；`你叫什么名字` → “由HRX开发的Yaxon…”（有重复措辞）；`你是谁` → “由HRX开发的Yaxon…”。
  - 分布外措辞：`请用一句话介绍你自己` → “由Hugging Face训练的人工智能助手”，与 HRX 不一致。检查 `self-cognition` 数据集 108 条：响应中没有 “Hugging Face” 标签，也没有“请用一句话介绍你自己”这条 prompt；属于 OOD 措辞泛化不足，不是数据污染。
  - 通用/领域能力：`空压机排气温度高`、`变频空压机 50Hz 压力上不去` 的 LoRA 回答与基座一样详细、连贯，没有塌缩成只答身份；说明未出现明显灾难性遗忘。
  - 结论：作为 108 条 self-cognition、1 轮左右的 smoke test，训练/加载/推理链路通过；身份学习基本成功。生产化建议：补充“一句话介绍自己/你在哪里训练/谁训练了你”等 paraphrase，增加身份数据多样性；不要只靠 108 条。领域能力验证仍需换领域数据集和 held-out 测试集。
- **验证流程工程化（2026-12-31）**：新增 `verify_adapter.sh`（自动定位 `adapter_config.json`、跑基座/LoRA、生成报告）、`eval_identity.py` + `data/identity_eval.jsonl`（identity/ood/domain 19 条）、`prepare_domain_eval.py`（校验 train/val/test 分组、合并 curated gold 与 test/val、keywords 抽取与泄漏检查）、`eval_domain.py`（复用 `eval_openai.py` 的 must_include/keywords/JSON 指标）、`healthcheck.sh`（Advisor/TrainBench/隧道/Access/torchao/三个 twinkle 补丁/adapter）、`build_provenance.py` + `export_artifacts.sh` provenance。新增 CI（`.github/workflows/ci.yml`）与 packctl/运行时补丁/评测脚本回归测试；本地 mock/假 venv/HTTP stub 均通过，`verify_adapter.sh --dry-run` 通过。
- **Bootstrap 日志降噪与健壮性（2026-12-31）**：会话重置后重新 bootstrap，出现 ensurepip 失败、`sitecustomize` 缺少 `wrapt`、virtualenv 不在 PATH、`bigframes` 与 `rich 15.0.0` 冲突、npm 更新提示、cloudflared 重新下载等噪音。已改进：`packctl` 检测到 ensurepip 缺失时直接用 virtualenv，不再先失败一次；bootstrap 导出 `~/.local/bin`、pip 加 `--no-warn-script-location`、npm 关闭 update-notifier/fund/audit、curl 加 `--no-progress-meter`；`start_cloudflared.sh` 等待 `Registered tunnel connection`；`train-kaggle` 设置 `manual_steps_blocking: false`，T4 注意事项不再显示为待办；启动/结束时强化 Access 警告。`sitecustomize` 的 wrapt 报错是 Kaggle 系统镜像噪音，可忽略；`bigframes`/`rich` 是系统包与 venv 内 `textual 8.2.8`（要求 `rich>=14.2.0`）的冲突，训练不使用 `bigframes`，不能靠 pin `rich<14` 消除。
- **版本锁定与 Access 自检（2026-12-31）**：`train-kaggle` 清单升到 `2026-12-r4`，固定 twinkle `b7262bb`、ms-swift `e3d7b81`、`qwen_vl_utils==0.0.14`、`deepspeed==0.20.4`、`torchao==0.18.0`；TrainBench 固定 `@modelscope/trainbench@0.0.1-dev1`；cloudflared 固定 `2026.12.2`。新增 `scripts/kaggle/check_access.sh`，并在 `start_all.sh` 启动 Named Tunnel 后自动检查；对 `workbench.wnf.asia` 实测为 `HTTP 200`、无 Access 跳转，确认当前公网可直接访问。bootstrap 还会在缺失时安装用户级 `wrapt`，消除 `sitecustomize` 噪音。

---

## 3. Packs / `train-kaggle`

```bash
python packs/packctl.py plan --packs core,advisor,train-kaggle
python packs/packctl.py plan --packs core,advisor,train-kaggle --json
```

结果：

- 12 个 manifest 均可加载；`train-kaggle` 的 `venv_args` 为 `["--system-site-packages"]`；
- plan 预览：`python3 -m venv --system-site-packages .../venvs/train-kaggle`；
- `train-kaggle` 设置 `manual_steps_blocking: false`，8 条 T4/Kaggle 注意事项仍展示但不计入 `manual_pending`；`packctl` 在 ensurepip 缺失时直接使用 virtualenv；
- `train-kaggle` 不包含 torch CUDA wheel；清单 r4 的 pip 组固定 twinkle `b7262bb`、ms-swift `e3d7b81`、`qwen_vl_utils==0.0.14`、`deepspeed==0.20.4`、`torchao==0.18.0`；
- Windows 上正确提示“非 Ubuntu”“需要 NVIDIA GPU”；
- **已验证（2026-12-31）**：Kaggle 上 `train-kaggle` 已实际安装（ms-swift 5.0.0.dev0 + twinkle 1.0.0.dev0）；`--system-site-packages` 复用系统 torch 2.11.0+cu130 可用。
- **未验证**：双卡 9B；以及 PEFT 0.21.2 与 transformers 5.20.2 / ms-swift 5 的完整训练链路（torchao + GradScaler 修复后继续）。

---

## 4. Kaggle / Cloudflare 脚本

### 4.1 Shell 语法

```bash
for f in scripts/*.sh scripts/kaggle/*.sh; do bash -n "$f"; done
```

结果：全部通过（含 `bootstrap.sh`、`check_kaggle.sh`、`install_cloudflared.sh`、`start_cloudflared.sh`、`check_access.sh`、`start_all.sh`、`stop_all.sh`）。

### 4.2 干跑与启动

- `bash scripts/kaggle/bootstrap.sh --dry-run`：通过，打印计划（检查 → packctl → Node → npm → 可选 cloudflared → start_all）；
- WSL 上 `EDGE_HOME=/home/hrx/edge-workbench bash scripts/kaggle/start_all.sh --no-trainbench --tunnel none`：
  - Advisor 启动成功，`/health` 返回 `status=ok`；
  - `stop_all.sh` 正常停止 Advisor（PID 文件/日志生效）；
- WSL 上 `check_kaggle.sh`：按预期因无 GPU 返回 1；`torch` 未安装/无 GPU 被标记为 warning/fail，说明检查逻辑有效；**Kaggle 2×T4 上已由用户跑通（见 §2.3）**。

### 4.3 cloudflared / Quick Tunnel

- `install_cloudflared.sh`：在 WSL 下载并安装 `cloudflared 2026.12.2` 成功（下载较慢，~38MB，曾中断后手动续传完成）；
- `TUNNEL_MODE=quick TUNNEL_TARGET_PORT=8765 start_cloudflared.sh`：
  - 成功创建 Quick Tunnel URL 并打印；
  - 进程存活、PID 文件写入；
  - 6 秒内对新 URL 做 curl 时 DNS 尚未解析（`Could not resolve host`），Quick Tunnel 提示“可能需要一些时间才能可达”；
  - **因此 Quick Tunnel 只记为“部分验证”**：URL 创建/进程/脚本链路通过，端到端 HTTPS 可达性未确认；
- **已验证（2026-12-31）**：Named Tunnel 在 Kaggle 上启动并连接；`workbench.wnf.asia` 可访问；TrainBench Host 允许通过 `TRAINBENCH_ALLOWED_HOSTS` 生效。
- **未验证/待处理**：Cloudflare Access 未配置（`check_access.sh` 返回 HTTP 200，公网可直接访问）；Access 登录循环未验证。

> 说明：Cloudflare Quick Tunnel 的 URL 每次重启变化，且没有 Access 保护；正式使用应走 Named Tunnel + Access。

### 4.4 Access 检查与版本固定

- `scripts/kaggle/check_access.sh` 使用 `curl -D -` 检查 `https://<host>/` 是否返回 `cloudflareaccess.com` 跳转；`start_all.sh` 在 Named Tunnel 启动后自动运行。
- 对 `workbench.wnf.asia` 实测：`HTTP 200 且未检测到 Access 跳转：workbench.wnf.asia 目前公网可直接访问`，因此 Access 仍需在 Cloudflare Zero Trust 控制台配置。
- 版本固定：`train-kaggle` r4 固定 twinkle/ms-swift 提交与 `qwen_vl_utils`/`deepspeed`/`torchao` 版本；`common.sh` 固定 `TRAINBENCH_NPM_SPEC=@modelscope/trainbench@0.0.1-dev1` 与 `CLOUDFLARED_VERSION=2026.12.2`，可用同名环境变量覆盖。
- 本地验证：WSL 中 `bash -n scripts/*.sh scripts/kaggle/*.sh` 通过；`bootstrap.sh --dry-run` 显示固定 npm 版本；`check_access.sh` 对公网地址返回预期警告。
- 产物导出：新增 `scripts/kaggle/export_artifacts.sh`；WSL 用假 `state/{trainbench/train,logs,packs}` 测试，成功生成 `exports/edge-workbench-artifacts-*.tar.gz`，包内包含 checkpoint/日志/marker，打印大小与 sha256，不包含 `venvs`。

---

## 5. Git / 提交与推送

- 本地仓库：`E:\AI_WORK\AI_DEV_LLM`；分支 `master`；远端 `origin` = `git@github.com:HrxSpace/AI_DEV_LLM.git`；
- 根 `.gitignore` 忽略 state/venv/模型/数据/checkpoint/日志/cloudflared/token/Kaggle 产物；
- 根 `.gitattributes` 统一 LF/CRLF；
- 提交内容：手册、启动工程、Kaggle/Cloudflare 脚本、T4 profile、文档、测试；
- **已 push** 到 `origin/master`（初始提交 `2910e31`，后续文档提交也已 push；`git status` 显示 `master...origin/master`）。

---

## 6. 未验证边界（汇总）

- Kaggle 上 `train-kaggle` 正确版本（ms-swift 5 dev）已安装；Qwen3.5-2B-Base FP16+SDPA LoRA 训练与 A/B 验证已通过；self-cognition OOD 措辞仍有 1 条不一致；
- ms-swift FP16 + SDPA 的 4B LoRA 训练、显存/NaN/OOM；
- 2×T4 双卡 9B（DeepSpeed/FSDP）；
- TrainBench 任务页操作、训练任务、导出/部署（页面已通过；训练仍待跑通）；
- GGUF 转换/量化/llama.cpp CUDA；
- Cloudflare Quick Tunnel 端到端可达性；Named Tunnel 已跑通，Access 未配置；
- Kaggle 上的 Git 认证与 push；
- 本地无 GPU，不能替代 T4 实测。

---

## 7. 复现命令

```bash
cd 03-示例工程/ubuntu-workbench

# Advisor / T4
python -m unittest discover -s advisor/tests -v
python -m compileall -q advisor packs

# Packs
python packs/packctl.py plan --packs core,advisor,train-kaggle --json

# Kaggle scripts
for f in scripts/*.sh scripts/kaggle/*.sh; do bash -n "$f"; done
bash scripts/kaggle/bootstrap.sh --dry-run
bash scripts/kaggle/check_access.sh workbench.wnf.asia || true
bash scripts/kaggle/export_artifacts.sh --help
bash scripts/kaggle/verify_adapter.sh --help
bash scripts/kaggle/healthcheck.sh --help
python3 scripts/kaggle/prepare_domain_eval.py --out-dir /tmp/domain_eval --include-val
python3 -m unittest discover -s ubuntu-workbench/packs/tests -v

# WSL（已装 core+advisor）
EDGE_HOME=$HOME/edge-workbench bash scripts/kaggle/start_all.sh --no-trainbench --tunnel none
curl -s http://127.0.0.1:8765/health
EDGE_HOME=$HOME/edge-workbench bash scripts/kaggle/stop_all.sh
```
