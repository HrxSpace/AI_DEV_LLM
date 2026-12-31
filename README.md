# AI_DEV_LLM

本仓库保存“开源大模型领域化与端侧部署”手册，以及 Ubuntu 单用户训练工作台启动工程。

## 从哪里开始

- 手册总入口：[`edge-llm-domain-handbook/README.md`](edge-llm-domain-handbook/README.md)
- 工作台设计与操作：[`02-实战手册/14-Ubuntu单用户训练工作台设计与实施.md`](edge-llm-domain-handbook/02-实战手册/14-Ubuntu单用户训练工作台设计与实施.md)
- 启动工程快速开始：[`03-示例工程/ubuntu-workbench/README.md`](edge-llm-domain-handbook/03-示例工程/ubuntu-workbench/README.md)
- Kaggle 双 T4 + Cloudflare：[`02-实战手册/15-Kaggle双T4开发与Cloudflare发布.md`](edge-llm-domain-handbook/02-实战手册/15-Kaggle双T4开发与Cloudflare发布.md)
- 本地验证记录：[`05-验证与记录/07-工作台验证记录.md`](edge-llm-domain-handbook/05-验证与记录/07-工作台验证记录.md)

## 当前工作流

1. **本地优先**：在本地（Windows + WSL Ubuntu 24.04，无 GPU）完成代码、Advisor/Packs、文档、脚本、Git 和 CPU 侧回归；
2. **GitHub 同步**：代码/文档/配置进 Git；模型权重、数据、checkpoint、venv、密钥不进 Git；
3. **Kaggle 验证**：用 2×T4 做 GPU 训练/导出验证；Kaggle 是临时 Notebook，不是 24/7 服务器；
4. **Cloudflare 映射**：用 Cloudflare Tunnel 暴露 Advisor/TrainBench；TrainBench 必须加 Access 保护；
5. **结果回流**：把 Kaggle 实测结果写回验证记录和知识库，再决定下一步。

## 本地快速检查

```powershell
cd E:\AI_WORK\AI_DEV_LLM\edge-llm-domain-handbook\03-示例工程
python -m unittest discover -s tests
python -m unittest discover -s ubuntu-workbench\advisor\tests
```

预期：`03-示例工程` 21 项测试通过（Windows 下运行时补丁测试跳过 1 项，Linux/CI 全跑）；Advisor 22 项通过；packctl 5 项通过。

```bash
cd edge-llm-domain-handbook/03-示例工程/ubuntu-workbench
bash scripts/check_ubuntu.sh
python3 packs/packctl.py plan --packs core,advisor,train-kaggle
python3 -m unittest discover -s packs/tests
```

## 远端

```text
git@github.com:HrxSpace/AI_DEV_LLM.git
```

> 本仓库不包含模型权重、训练数据、checkpoint、venv、Cloudflare 凭据或 GitHub token。Kaggle 2×T4 上已完成 Qwen3.5-2B-Base FP16 LoRA 训练（162 步）与 A/B 验证；4B/9B、领域 held-out 评测、GGUF 导出与 Cloudflare Access 仍待验证。详细记录见 `edge-llm-domain-handbook/05-验证与记录/08-Kaggle本地适配验证记录.md` 与 `09-Qwen3.5-2B-LoRA-self-cognition实验记录.md`。
