"""Fine-tune BERT for aspect-level sentiment classification.

    python notebooks/train_bert.py --epochs 3

Writes: models/bert/            (transformers save_pretrained artefacts)
        docs/metrics/bert_metrics.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import torch
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from torch.utils.data import DataLoader, Dataset
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    Trainer,
    TrainingArguments,
)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

LABELS = ["Negative", "Neutral", "Positive"]
DEFAULT_MODEL = "bert-base-uncased"
MAX_LEN = 96


class PairDataset(Dataset):
    def __init__(self, texts, labels, tokenizer, max_len=MAX_LEN):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        enc = self.tokenizer(
            self.texts[idx],
            truncation=True,
            max_length=self.max_len,
            padding="max_length",
            return_tensors="pt",
        )
        return {
            "input_ids": enc["input_ids"].squeeze(0),
            "attention_mask": enc["attention_mask"].squeeze(0),
            "labels": torch.tensor(self.labels[idx], dtype=torch.long),
        }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--lr", type=float, default=2e-5)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    df = pd.read_csv(ROOT / "data" / "educational_absa_synthetic_5000.csv")
    if args.limit:
        df = df.head(args.limit)

    texts = (df["aspect"].astype(str) + ": " + df["review_text"].astype(str)).tolist()
    labels = LabelEncoder().fit(LABELS).transform(df["sentiment"].str.title())
    X_train, X_val, y_train, y_val = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForSequenceClassification.from_pretrained(
        args.model, num_labels=len(LABELS), id2label={i: l for i, l in enumerate(LABELS)}
    )

    out_dir = ROOT / "models" / "bert"
    out_dir.mkdir(parents=True, exist_ok=True)
    metrics_dir = ROOT / "docs" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)

    training_args = TrainingArguments(
        output_dir=str(ROOT / "models" / "_runs" / "bert"),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        learning_rate=args.lr,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        logging_steps=50,
        report_to=[],
        seed=42,
    )

    def compute_metrics(eval_pred):
        logits, golds = eval_pred
        preds = logits.argmax(axis=-1)
        report = classification_report(golds, preds, target_names=LABELS, output_dict=True,
                                       zero_division=0)
        compute_metrics.last = {"report": report, "preds": preds, "golds": golds}
        return {
            "accuracy": accuracy_score(golds, preds),
            "f1": report["macro avg"]["f1-score"],
        }

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=PairDataset(X_train, y_train, tokenizer),
        eval_dataset=PairDataset(X_val, y_val, tokenizer),
        compute_metrics=compute_metrics,
    )
    trainer.train()

    trainer.save_model(str(out_dir))
    tokenizer.save_pretrained(str(out_dir))

    result = trainer.evaluate()
    extra = getattr(compute_metrics, "last", {})
    metrics = {
        "model": "bert",
        "accuracy": result.get("eval_accuracy"),
        "macro_f1": result.get("eval_f1"),
        "classification_report": extra.get("report"),
        "confusion_matrix": confusion_matrix(
            extra.get("golds", []), extra.get("preds", [])
        ).tolist() if extra.get("golds") is not None else [],
        "labels": LABELS,
        "base_model": args.model,
    }
    (metrics_dir / "bert_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"saved checkpoint -> {out_dir}")


if __name__ == "__main__":
    main()
