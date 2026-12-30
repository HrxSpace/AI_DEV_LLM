#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRL GKD（Generalized Knowledge Distillation）示例模板：同词表师生蒸馏。

适用：学生与教师使用同一 tokenizer（例如 Qwen3.5-0.8B 学生 + Qwen3.5-4B 教师），
      需要单机多卡/大显存；不是端侧必做步骤，云端 API 教师可用“响应蒸馏 + SFT”替代。
参考：https://huggingface.co/docs/trl/main/en/gkd_trainer
  - lmbda=0.0 时为监督 JSD；lmbda=1.0 时为 on-policy JSD；0<lmbda<1 混合；
  - seq_kd=True 且 lmbda=0.0 时退化为教师生成序列的监督微调（Sequence-Level KD）；
  - beta=0 近似 forward KL，beta=1 近似 reverse KL。
注意：TRL 的 GKD 位于 trl.experimental.gkd，API 可能随版本变化；请以安装版本文档为准。
      本脚本仅作模板，未在无 GPU 环境下实跑训练。

示例：
  python train/gkd_trl_qwen35.py --student Qwen/Qwen3.5-0.8B --teacher Qwen/Qwen3.5-4B ^
      --train data/train.jsonl --out outputs/gkd-qwen35-0.8b
"""
from __future__ import annotations

import argparse
import os


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--student", default="Qwen/Qwen3.5-0.8B")
    ap.add_argument("--teacher", default="Qwen/Qwen3.5-4B")
    ap.add_argument("--train", default="data/train.jsonl")
    ap.add_argument("--eval", default="data/val.jsonl")
    ap.add_argument("--out", default="outputs/gkd-qwen35-0.8b")
    ap.add_argument("--lmbda", type=float, default=0.5)
    ap.add_argument("--beta", type=float, default=0.5)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--epochs", type=float, default=2.0)
    ap.add_argument("--batch-size", type=int, default=1)
    ap.add_argument("--grad-accum", type=int, default=8)
    args = ap.parse_args()

    import torch  # noqa: F401
    from datasets import load_dataset
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl.experimental.gkd import GKDConfig, GKDTrainer

    tokenizer = AutoTokenizer.from_pretrained(args.student, trust_remote_code=True)
    student = AutoModelForCausalLM.from_pretrained(args.student, torch_dtype=torch.bfloat16, trust_remote_code=True)
    teacher = AutoModelForCausalLM.from_pretrained(args.teacher, torch_dtype=torch.bfloat16, trust_remote_code=True)

    data_files = {"train": args.train}
    if args.eval and os.path.exists(args.eval):
        data_files["eval"] = args.eval
    ds = load_dataset("json", data_files=data_files)

    config = GKDConfig(
        output_dir=args.out,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=args.grad_accum,
        learning_rate=args.lr,
        num_train_epochs=args.epochs,
        lmbda=args.lmbda,
        beta=args.beta,
        seq_kd=False,
        logging_steps=10,
        save_steps=200,
        bf16=torch.cuda.is_available() and torch.cuda.is_bf16_supported(),
        report_to="none",
        seed=42,
    )
    trainer = GKDTrainer(
        model=student,
        teacher_model=teacher,
        args=config,
        processing_class=tokenizer,
        train_dataset=ds["train"],
        eval_dataset=ds.get("eval"),
    )
    trainer.train()
    trainer.save_model(args.out)
    tokenizer.save_pretrained(args.out)
    print(f"GKD 完成：{args.out}")


if __name__ == "__main__":
    main()
