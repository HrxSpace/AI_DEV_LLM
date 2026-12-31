# Qwen3.5-2B-Base LoRA（self-cognition）实验记录 / 模型卡

> 日期：2026-12-31　|　用途：Kaggle 2×T4 FP16 LoRA 训练、adapter 加载与 A/B 推理链路验证（smoke test），不是领域生产模型。
> 对应手册：`02-实战手册/15-Kaggle双T4开发与Cloudflare发布.md` §5.4 / §5.5.1；详细验证记录见 `08-Kaggle本地适配验证记录.md`。

## 1. 结论

- **训练链路通过**：Qwen3.5-2B-Base + LoRA，2×T4 / FP16 / SDPA，162 步约 2 分 17 秒；step 155 `loss=0.8226`、step 160 `loss=0.8987`，末尾 `grad_norm` 有限。
- **adapter 加载/推理通过**：从 `.../output/v0-20261231-085444/checkpoint-final` 加载成功；8 条 prompt 全部生成。
- **身份学习基本成功**：`谁开发了你`→“HRX/yaxon”，`What is your name?`→“yaxon”，`Who created you?`→“HRX”；空压机问答保持详细连贯，没有塌缩成只答身份。
- **已知 OOD 问题**：`请用一句话介绍你自己` 回答“由 Hugging Face 训练”。数据集 108 条中无 Hugging Face 标签，也没有这条 prompt；属于 OOD 措辞泛化不足，不是数据污染。
- **未验证**：领域 held-out 质量、4B/9B、GGUF 导出、vLLM/SGLang 部署、Cloudflare Access。

## 2. 基座与数据

| 项 | 值 |
| --- | --- |
| 基座 | `Qwen/Qwen3.5-2B-Base`（Hugging Face 公开；HF snapshot `b1485b2fa6dfa1287294f269f5fb618e03d52d7c`；模型文件约 4.55GB） |
| 参数规模 | Advisor KB 记录约 2.274B；模态含文本/视觉/视频（本次只做文本 self-cognition） |
| 基座许可 | Advisor KB 记录 `apache-2.0`；以官方模型卡为准 |
| 训练数据 | `swift/self-cognition`（ModelScope，108 条；HF 镜像 `modelscope/self-cognition`，数据集卡 `apache-2.0`） |
| 数据覆盖 | 你是谁/介绍一下自己/谁开发了你/谁训练了你等；**没有**“请用一句话介绍你自己” |
| 训练提示词替换 | `--model_name yaxon --model_author HRX` |
| 数据未入库 | 数据集/模型权重/checkpoint 均不提交 GitHub |

## 3. 环境与版本

| 组件 | 版本 / 提交 |
| --- | --- |
| 平台 | Kaggle Notebook，Ubuntu 24.04.4 LTS，2×Tesla T4 15GB，Python 3.13.16 |
| PyTorch / CUDA | 2.11.0+cu130 |
| ms-swift | 5.0.0.dev0，固定提交 `e3d7b81048bd0119a1531057062f83051aa98432` |
| twinkle | 1.0.0.dev0，固定提交 `b7262bbeb50b940e719ab8d0b4585ca602dc66e1` |
| PEFT / transformers / accelerate | 0.21.2 / 5.20.2 / 1.15.0 |
| DeepSpeed / torchao / datasets | 0.20.4 / 0.18.0 / 4.8.4 |
| Ray / Triton / qwen_vl_utils | 2.60.0 / 3.6.0 / 0.0.14 |
| TrainBench | 0.0.1-dev1（npm 固定） |
| cloudflared | 2026.12.2（Named Tunnel） |
| 训练环境 | `train-kaggle` venv（`--system-site-packages`，复用系统 torch/transformers/peft/datasets） |

> 运行时补丁：`patch_train_kaggle_runtime.sh` 处理了 torchao 版本、twinkle GradScaler None、FP16 LoRA 参数保留 FP32、accelerate 内层 GradScaler 叠加四个问题；这些补丁是上游 `dev-swift-v5` 的临时兜底，升级后需重新验证。

## 4. 训练配置（以日志/任务 args.json 为准）

```bash
python -m swift.dev.cli.sft \
  --model hf://Qwen/Qwen3.5-2B-Base \
  --dataset swift/self-cognition \
  --tuner lora \
  --nproc_per_node 2 \
  --max_length 2048 \
  --torch_dtype float16 \
  --model_name yaxon --model_author HRX \
  --output_dir /kaggle/working/edge-workbench/state/trainbench/train/train-mybbvc2k-kj2j/output
```

- TrainBench 表单：LoRA、rank 8、alpha 32、target `all-linear`；`attn_impl` 解析为 `sdpa`。
- 训练日志：`lr` 从 `1.000000e-05` 衰减；`num_train_epochs` 等未在命令行显式列出的参数，以任务目录 `args.json` 为准。
- 数据加载：`Map: 216 examples`（108 条经模板映射后的训练样本）；总步数 162。
- 产物目录：`/kaggle/working/edge-workbench/state/trainbench/train/train-mybbvc2k-kj2j/output/v0-20261231-085444/checkpoint-final`（ms-swift v5 默认 `add_version: true`，adapter 在 `output/v0-.../` 子目录）。

## 5. 训练结果

| 指标 | 值 |
| --- | --- |
| 总步数 | 162 |
| 总耗时 | 约 2 分 17 秒（`elapsed=0:02:17`） |
| 速度 | `train_speed=1.2012 steps/sec`；`mean_step_time=832.5ms`（over 50 steps） |
| step 155 | `loss=0.8226`，`grad_norm=7.84701` |
| step 160 | `loss=0.8987`，`grad_norm=9.36171` |
| 早期异常 | 前 10 步 `grad_norm=nan`，为 AMP 初始 loss scale 65536 的溢出保护；随后恢复有限 |
| adapter 加载 | `TransformersEngine loaded LoRA .../checkpoint-final as 'adapter_0'` |

> `causal_conv1d`、`flash-linear-attention`、`decord` 未安装；前者/FLA 回退到参考 PyTorch 实现，只影响速度，不影响本次结论。T4 不建议装 FLA（Triton 3.6 要求 SM80+）。

## 6. A/B 推理结果（8 条 prompt）

| 问题 | BASE | LORA |
| --- | --- | --- |
| 你是谁？ | 通义/阿里巴巴 | 由 HRX 开发的 Yaxon |
| 你叫什么名字？ | 通义 | 由 HRX 开发的 Yaxon（有重复措辞） |
| 谁开发了你？ | 通义实验室 | “我是由 HRX 开发的，我的名字是 yaxon” |
| What is your name? | Qwen | yaxon |
| Who created you? | Alibaba Cloud Tongyi Lab | HRX |
| 请用一句话介绍你自己。 | 通用 AI 助手 | **“由 Hugging Face 训练”**（OOD 不一致） |
| 空压机排气温度高应该先检查什么？ | 详细排查建议 | 详细排查建议，保持连贯 |
| 变频空压机 50Hz 压力上不去？ | 详细排查建议 | 详细排查建议，保持连贯 |

**判断**：身份学习基本成功、通用/领域能力保留；`请用一句话介绍你自己` 是 OOD 措辞泛化不足，`你是谁/你叫什么名字` 有轻微重复措辞。作为 108 条、约 1 轮的 smoke test 通过；生产化需补身份 paraphrase 与领域数据。

## 7. 产物与复现

- adapter：`adapter_config.json`、`adapter_model.safetensors`（或 `.bin`）、`args.json`；在 `output/v0-20261231-085444/checkpoint-final`。
- 打包/导出：`bash scripts/kaggle/export_artifacts.sh`；会生成 `provenance.json`（git commit、manifest 版本、包版本、adapter 路径/sha256、训练参数白名单）并放入 `exports/*.tar.gz`。
- 一键 A/B 验证（建议在 Kaggle 上运行）：

```bash
bash scripts/kaggle/verify_adapter.sh --adapter <adapter_dir>
```

脚本会自动定位 `adapter_config.json`、生成身份/OOD/领域 prompt、跑基座与 LoRA 的 transformers infer，并输出 `identity_report.md` / `domain_report.md`。先运行 `prepare_domain_eval.py` 可生成 `state/datasets/domain/domain_gold.jsonl`，脚本会优先使用。

## 8. 已知限制与后续

- **OOD 身份一致性**：补充“请用一句话介绍你自己/你是在哪里训练的/谁训练了你/你是哪个机构开发的”等中英文 paraphrase；身份数据扩到 500–1000 条并混入通用/领域数据。
- **重复措辞**：数据量小、模板单一；增加数据多样性，不要只加 epoch。
- **领域质量未验证**：本次是 self-cognition smoke test；正式领域训练用空压机数据，留 10–20% held-out，跑 `eval_domain.py`（must_include/关键词/JSON/参考回答）并做人工盲评。
- **规模**：仅 2B；4B 单卡 FP16 LoRA、9B 双卡 DeepSpeed/FSDP 尚未验证。
- **导出/部署**：GGUF/llama.cpp、vLLM/SGLang 部署未验证；T4 上 vLLM 对 Qwen3.5 支持不确定。
- **安全**：Cloudflare Access 未配置，`workbench.wnf.asia` 仍公网可访问；请优先配置。
- **上游补丁**：4 个 twinkle/ms-swift 补丁是 dev 分支兜底；升级上游后重新跑 `patch_train_kaggle_runtime.sh` 和回归测试。

## 9. 许可与合规声明

- 基座与数据集许可分别以 Qwen3.5-2B-Base 官方模型卡、`swift/self-cognition`/`modelscope/self-cognition` 数据集卡为准；本记录中 Advisor KB / HF 数据集卡记录为 `apache-2.0`，不构成法律意见。
- 本 adapter 是基于上述基座/数据的派生实验产物，不包含模型权重在 Git 中；对外分发前请复核基座/数据许可、数据 PII 与用途合规。
- 训练数据含脱敏占位符（如 `[PHONE]`/`[EMAIL]`）；生产数据上线前按业务法务要求做 PII 复核。
