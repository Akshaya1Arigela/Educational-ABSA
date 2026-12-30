"""Train the Bi-LSTM aspect-sentiment classifier.

    python notebooks/train_bilstm.py --epochs 10

Data contract: every row of data/educational_absa_synthetic_5000.csv becomes a
"{aspect}: {review_text}" pair labelled Positive / Negative / Neutral — exactly
the input format used by backend/app/ml/predictor.py at inference time.

Writes: models/bilstm/bilstm.pt, models/bilstm/arch.json
        docs/metrics/bilstm_metrics.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from torch.utils.data import DataLoader, Dataset
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.ml.bilstm import BiLSTMClassifier  # noqa: E402

LABELS = ["Negative", "Neutral", "Positive"]
TOKENIZER_NAME = "bert-base-uncased"
MAX_LEN = 96


class ReviewDataset(Dataset):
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
            "label": torch.tensor(self.labels[idx], dtype=torch.long),
        }


def build_pairs(df: pd.DataFrame) -> tuple[list[str], list[str]]:
    texts = (df["aspect"].astype(str) + ": " + df["review_text"].astype(str)).tolist()
    labels = df["sentiment"].str.title().tolist()
    return texts, labels


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--lr", type=float, default=2e-3)
    parser.add_argument("--limit", type=int, default=0, help="debug subset size")
    args = parser.parse_args()

    df = pd.read_csv(ROOT / "data" / "educational_absa_synthetic_5000.csv")
    if args.limit:
        df = df.head(args.limit)
    texts, labels = build_pairs(df)

    enc = LabelEncoder().fit(LABELS)
    y = enc.transform(labels)

    X_train, X_val, y_train, y_val = train_test_split(
        texts, y, test_size=0.2, random_state=42, stratify=y
    )

    tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_NAME)
    train_loader = DataLoader(
        ReviewDataset(X_train, y_train, tokenizer), batch_size=args.batch_size, shuffle=True
    )
    val_loader = DataLoader(ReviewDataset(X_val, y_val, tokenizer), batch_size=args.batch_size)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = BiLSTMClassifier(vocab_size=tokenizer.vocab_size).to(device)

    weights = torch.bincount(torch.tensor(y_train), minlength=3).float()
    weights = weights.sum() / (len(weights) * weights)
    criterion = nn.CrossEntropyLoss(weight=weights.to(device))
    optim = torch.optim.Adam(model.parameters(), lr=args.lr)

    best_f1 = 0.0
    out_dir = ROOT / "models" / "bilstm"
    out_dir.mkdir(parents=True, exist_ok=True)

    for epoch in range(1, args.epochs + 1):
        model.train()
        total_loss = 0.0
        for batch in train_loader:
            optim.zero_grad()
            logits = model(
                batch["input_ids"].to(device), batch["attention_mask"].to(device)
            )
            loss = criterion(logits, batch["label"].to(device))
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optim.step()
            total_loss += float(loss.item())

        # ---- evaluation ----
        model.eval()
        preds, golds = [], []
        with torch.no_grad():
            for batch in val_loader:
                logits = model(
                    batch["input_ids"].to(device), batch["attention_mask"].to(device)
                )
                preds.extend(torch.argmax(logits, dim=1).cpu().numpy().tolist())
                golds.extend(batch["label"].numpy().tolist())

        report = classification_report(
            golds, preds, target_names=LABELS, output_dict=True, zero_division=0
        )
        acc = accuracy_score(golds, preds)
        macro_f1 = report["macro avg"]["f1-score"]
        print(
            f"epoch {epoch:02d} | loss {total_loss / max(1, len(train_loader)):.4f} | "
            f"acc {acc:.4f} | macro-F1 {macro_f1:.4f}"
        )

        if macro_f1 >= best_f1:
            best_f1 = macro_f1
            torch.save(model.state_dict(), out_dir / "bilstm.pt")
            (out_dir / "arch.json").write_text(
                json.dumps(
                    {
                        "vocab_size": tokenizer.vocab_size,
                        "embed_dim": 128,
                        "hidden_dim": 128,
                        "output_dim": len(LABELS),
                        "dropout": 0.3,
                        "tokenizer": TOKENIZER_NAME,
                        "labels": LABELS,
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )

    metrics = {
        "model": "bilstm",
        "accuracy": acc,
        "macro_f1": best_f1,
        "classification_report": report,
        "confusion_matrix": confusion_matrix(golds, preds).tolist(),
        "labels": LABELS,
    }
    metrics_dir = ROOT / "docs" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    (metrics_dir / "bilstm_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"saved checkpoint -> {out_dir} (macro-F1 {best_f1:.4f})")


if __name__ == "__main__":
    main()
