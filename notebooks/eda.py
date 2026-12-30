"""Exploratory data analysis for the ABSA dataset.

    python notebooks/eda.py

Prints class balance, aspect coverage and per-institution stats, and saves
plots to docs/metrics/eda_*.png (matplotlib headless).
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "metrics"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> None:
    df = pd.read_csv(ROOT / "data" / "educational_absa_synthetic_5000.csv")
    aspects = pd.read_csv(ROOT / "data" / "absa_aspect_dictionary.csv")

    print(f"rows={len(df)} institutions={df.institution_id.nunique()} aspects={df.aspect.nunique()}")
    print("\nSentiment balance:\n", df.sentiment.value_counts(normalize=True).round(3))
    print("\nRows per aspect:\n", df.aspect.value_counts())
    print("\nAspect dictionary:\n", aspects.to_string(index=False))

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    sentiment_order = ["Positive", "Neutral", "Negative"]
    df.sentiment.value_counts().reindex(sentiment_order).plot.bar(ax=axes[0], color=["#2f9e44", "#f0a500", "#e03131"])
    axes[0].set_title("Overall sentiment distribution")
    axes[0].set_ylabel("reviews")

    counts = df.groupby(["aspect", "sentiment"]).size().unstack(fill_value=0)
    counts.reindex(columns=[c for c in sentiment_order if c in counts.columns]).plot.bar(
        stacked=True, ax=axes[1], color=["#2f9e44", "#f0a500", "#e03131"]
    )
    axes[1].set_title("Aspect × sentiment")
    axes[1].tick_params(axis="x", rotation=45)

    fig.tight_layout()
    path = OUT / "eda_overview.png"
    fig.savefig(path, dpi=120)
    print(f"\nplot -> {path}")


if __name__ == "__main__":
    main()
