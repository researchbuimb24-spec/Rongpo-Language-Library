"""Fine-tune NLLB-200-distilled-600M with LoRA on VERIFIED Rongpo parallel data.

IMPORTANT:
- Only run this script once a native-speaker-verified parallel corpus exists.
- Clearly tag any synthetic/back-translated examples with ``"synthetic": true``.
  By default this script refuses synthetic-only training sets and logs exact
  counts of verified vs. synthetic rows.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def validate_training_data(records: list[dict], *, allow_synthetic: bool = False) -> tuple[int, int]:
    verified = sum(1 for r in records if r.get("status") == "verified" and not r.get("synthetic"))
    synthetic = sum(1 for r in records if r.get("synthetic"))
    if verified == 0:
        raise ValueError(
            "Refusing to fine-tune: 0 verified native-speaker parallel sentences found. "
            "Do NOT train a neural MT model solely on unverified or synthetic data."
        )
    if synthetic > 0 and not allow_synthetic:
        raise ValueError(
            f"Found {synthetic} synthetic rows; pass --allow-synthetic explicitly "
            "if you intend to mix labeled synthetic examples with verified data."
        )
    return verified, synthetic


def main() -> None:
    parser = argparse.ArgumentParser(description="Fine-tune NLLB-200-distilled-600M with LoRA for Rongpo")
    parser.add_argument("--train-jsonl", required=True, help="Path to train.jsonl from data_pipeline")
    parser.add_argument("--output-dir", default="models/nllb-rongpo-lora")
    parser.add_argument("--base-model", default="facebook/nllb-200-distilled-600M")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--lora-r", type=int, default=16)
    parser.add_argument("--allow-synthetic", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Validate data counts without launching training")
    args = parser.parse_args()

    records = load_jsonl(Path(args.train_jsonl))
    verified, synthetic = validate_training_data(records, allow_synthetic=args.allow_synthetic)
    print(f"Data check passed: {len(records)} total | {verified} verified | {synthetic} synthetic")

    if args.dry_run:
        return

    from datasets import Dataset  # type: ignore[import-not-found]
    from peft import LoraConfig, TaskType, get_peft_model  # type: ignore[import-not-found]
    from transformers import (  # type: ignore[import-not-found]
        AutoModelForSeq2SeqLM,
        AutoTokenizer,
        DataCollatorForSeq2Seq,
        Seq2SeqTrainer,
        Seq2SeqTrainingArguments,
    )

    tokenizer = AutoTokenizer.from_pretrained(args.base_model)
    base_model = AutoModelForSeq2SeqLM.from_pretrained(args.base_model)
    lora_cfg = LoraConfig(
        task_type=TaskType.SEQ_2_SEQ_LM,
        r=args.lora_r,
        lora_alpha=args.lora_r * 2,
        lora_dropout=0.05,
        target_modules=["q_proj", "v_proj"],
    )
    model = get_peft_model(base_model, lora_cfg)

    def format_row(row: dict) -> dict:
        src = f"<src:{row.get('source_lang', 'hi')}> <tgt:{row.get('target_lang', 'rongpo')}> {row['source_text']}"
        tgt = row["target_text"]
        model_inputs = tokenizer(src, max_length=128, truncation=True)
        labels = tokenizer(text_target=tgt, max_length=128, truncation=True)
        model_inputs["labels"] = labels["input_ids"]
        return model_inputs

    ds = Dataset.from_list(records).map(format_row, remove_columns=list(records[0].keys()))
    train_args = Seq2SeqTrainingArguments(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        learning_rate=args.lr,
        per_device_train_batch_size=8,
        save_strategy="epoch",
        fp16=False,
        logging_steps=10,
    )
    trainer = Seq2SeqTrainer(
        model=model,
        args=train_args,
        train_dataset=ds,
        data_collator=DataCollatorForSeq2Seq(tokenizer, model=model),
    )
    trainer.train()
    model.save_pretrained(args.output_dir)
    print(f"Saved LoRA adapter to {args.output_dir}")


if __name__ == "__main__":
    main()
