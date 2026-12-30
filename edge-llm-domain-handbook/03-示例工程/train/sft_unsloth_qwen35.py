#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unsloth 微调 Qwen3.5（LoRA/bf16）示例模板。

依据 Unsloth 官方 Qwen3.5 微调指南（2026-12）整理：
  https://unsloth.ai/docs/models/qwen3.5/fine-tune.md
关键提醒（请务必读）：
  - Qwen3.5 需要 transformers v5；先按 Unsloth 官方安装最新版，再运行本脚本；
  - 官方不建议对 Qwen3.5 使用 4-bit QLoRA（量化差异较大），默认 load_in_4bit=False；
  - 显存参考（bf16 LoRA）：0.8B≈3GB、2B≈5GB、4B≈10GB、9B≈22GB、27B≈56GB、35B-A3B≈74GB；
  - 本脚本是“文本 SFT”最小示例；多模态（图像/视频）微调请改用 FastVisionModel 并参考官方 Vision notebook；
  - 训练完成后务必用与训练一致的 chat template 做推理，否则可能复读/不停止。

用法（在已安装 Unsloth 的环境中）：
  python train/sft_unsloth_qwen35.py --model Qwen/Qwen3.5-4B --train data/train.jsonl --val data/val.jsonl --out outputs/qwen35-4b-lora
"""
from __future__ import annotations

import argparse
import os


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen3.5-4B")
    ap.add_argument("--train", default="data/train.jsonl")
    ap.add_argument("--val", default="data/val.jsonl")
    ap.add_argument("--out", default="outputs/qwen35-4b-lora")
    ap.add_argument("--max-seq-length", type=int, default=4096)
    ap.add_argument("--epochs", type=float, default=3.0)
    ap.add_argument("--lora-rank", type=int, default=16)
    ap.add_argument("--learning-rate", type=float, default=1e-4)
    ap.add_argument("--load-in-4bit", action="store_true", help="不推荐用于 Qwen3.5，仅显存极端受限时尝试")
    ap.add_argument("--no-merge", action="store_true", help="只保存 LoRA 适配器，不合并 16-bit")
    args = ap.parse_args()

    # 延迟导入：允许在无 GPU 环境下做语法检查/阅读
    import torch  # noqa: F401
    from datasets import load_dataset
    from unsloth import FastLanguageModel
    from trl import SFTConfig, SFTTrainer

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=args.max_seq_length,
        load_in_4bit=args.load_in_4bit,   # Qwen3.5 官方不建议 4-bit
        load_in_16bit=not args.load_in_4bit,
        full_finetuning=False,
    )
    model = FastLanguageModel.get_peft_model(
        model,
        r=args.lora_rank,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_alpha=args.lora_rank,
        lora_dropout=0.0,
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=3407,
        max_seq_length=args.max_seq_length,
    )

    data_files = {"train": args.train}
    if args.val and os.path.exists(args.val):
        data_files["eval"] = args.val
    ds = load_dataset("json", data_files=data_files)

    def format_example(ex):
        # 使用基座自带 chat template，保证与推理端一致
        text = tokenizer.apply_chat_template(ex["messages"], tokenize=False, add_generation_prompt=False)
        return {"text": text}

    train_ds = ds["train"].map(format_example, remove_columns=ds["train"].column_names)
    eval_ds = ds["eval"].map(format_example, remove_columns=ds["eval"].column_names) if "eval" in ds else None

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=train_ds,
        eval_dataset=eval_ds,
        args=SFTConfig(
            output_dir=args.out,
            max_seq_length=args.max_seq_length,
            per_device_train_batch_size=1,
            per_device_eval_batch_size=1,
            gradient_accumulation_steps=8,
            num_train_epochs=args.epochs,
            learning_rate=args.learning_rate,
            lr_scheduler_type="cosine",
            warmup_ratio=0.1,
            logging_steps=10,
            save_steps=200,
            eval_strategy="steps" if eval_ds is not None else "no",
            eval_steps=200 if eval_ds is not None else None,
            optim="adamw_8bit",          # MoE 模型请改用 adamw_torch
            bf16=torch.cuda.is_available() and torch.cuda.is_bf16_supported(),
            seed=3407,
            dataset_num_proc=1,
            report_to="none",
        ),
    )
    trainer.train()
    if not args.no_merge:
        model.save_pretrained_merged(args.out + "-merged", tokenizer, save_method="merged_16bit")
        print(f"已保存合并后的 16-bit 权重：{args.out}-merged")
    else:
        model.save_pretrained(args.out)
        tokenizer.save_pretrained(args.out)
        print(f"已保存 LoRA 适配器：{args.out}")


if __name__ == "__main__":
    main()
