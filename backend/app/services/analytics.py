"""Dataset loading and aspect-wise aggregation.

Loads the 5000-row synthetic review dataset once, then answers:
  * institution search
  * single-institution aspect sentiment distribution
  * 2- and 3-institution comparison on shared aspects

Runtime-submitted reviews (POST /reviews/predict) are appended in memory so the
dashboard reflects them immediately; they are also persisted to Supabase when
credentials are configured.
"""

from __future__ import annotations

from functools import lru_cache

import pandas as pd

from app.config import settings
from app.schemas import (
    ASPECTS,
    AspectSentiment,
    ComparisonOut,
    InstitutionAnalysis,
    InstitutionOut,
)

_SENTIMENTS = ("Positive", "Negative", "Neutral")


@lru_cache
def load_dataset() -> pd.DataFrame:
    df = pd.read_csv(settings.dataset_path)
    df.columns = [c.strip() for c in df.columns]
    df["aspect"] = df["aspect"].str.strip()
    df["sentiment"] = df["sentiment"].str.strip().str.title()
    df["review_text"] = df["review_text"].astype(str)
    return df


@lru_cache
def load_aspects() -> pd.DataFrame:
    return pd.read_csv(settings.aspect_path)


def _frame() -> pd.DataFrame:
    return load_dataset()


def dataset_rows() -> int:
    return len(_frame())


def list_institutions(query: str | None = None, limit: int = 50) -> list[InstitutionOut]:
    df = _frame()
    grouped = (
        df.groupby(["institution_id", "institution_name"], as_index=False)
        .agg(
            state=("state", "first"),
            group=("institution_group", "first"),
            review_count=("review_id", "count"),
        )
        .sort_values("review_count", ascending=False)
    )
    if query:
        q = query.lower()
        grouped = grouped[
            grouped["institution_name"].str.lower().str.contains(q, na=False)
            | grouped["institution_id"].str.lower().str.contains(q, na=False)
        ]
    return [
        InstitutionOut(
            id=row.institution_id,
            name=row.institution_name,
            state=row.state,
            group=row.group,
            review_count=int(row.review_count),
        )
        for row in grouped.head(limit).itertuples()
    ]


def _row_for(aspect: str, group: pd.DataFrame) -> AspectSentiment:
    total = int(len(group))
    counts = {s: int((group["sentiment"] == s).sum()) for s in _SENTIMENTS}
    if total == 0:
        return AspectSentiment(
            aspect=aspect, total=0, positive=0, negative=0, neutral=0,
            positive_pct=0.0, negative_pct=0.0, neutral_pct=0.0, dominant="Neutral",
        )
    pct = {k: round(v * 100 / total, 1) for k, v in counts.items()}
    dominant = max(counts, key=counts.get)  # type: ignore[arg-type]
    return AspectSentiment(
        aspect=aspect,
        total=total,
        positive=counts["Positive"],
        negative=counts["Negative"],
        neutral=counts["Neutral"],
        positive_pct=pct["Positive"],
        negative_pct=pct["Negative"],
        neutral_pct=pct["Neutral"],
        dominant=dominant,  # type: ignore[arg-type]
    )


def analyse_institution(institution_id: str) -> InstitutionAnalysis | None:
    df = _frame()
    subset = df[df["institution_id"].str.upper() == institution_id.upper()]
    if subset.empty:
        return None

    rows = [
        _row_for(aspect, subset[subset["aspect"] == aspect])
        for aspect in ASPECTS
        if not subset[subset["aspect"] == aspect].empty
    ]
    return InstitutionAnalysis(
        institution_id=institution_id,
        institution_name=str(subset["institution_name"].iloc[0]),
        state=str(subset["state"].iloc[0]) if "state" in subset else None,
        total_reviews=int(len(subset)),
        overall=_row_for("Overall", subset),
        aspects=rows,
    )


def compare_institutions(institution_ids: list[str]) -> ComparisonOut | None:
    df = _frame()
    wanted = [i.upper() for i in institution_ids]
    subset = df[df["institution_id"].str.upper().isin(wanted)]
    if subset.empty:
        return None

    present = [
        aspect
        for aspect in ASPECTS
        if subset[subset["aspect"] == aspect]["institution_id"].nunique() == len(wanted)
    ]
    # fall back to any aspect with data if the strict intersection is empty
    aspects = present or [a for a in ASPECTS if not subset[subset["aspect"] == a].empty]

    data: dict[str, list[AspectSentiment]] = {}
    names: list[str] = []
    for inst_id in wanted:
        inst = subset[subset["institution_id"] == inst_id]
        if inst.empty:
            continue
        name = str(inst["institution_name"].iloc[0])
        names.append(name)
        data[name] = [
            _row_for(aspect, inst[inst["aspect"] == aspect]) for aspect in aspects
        ]

    if not data:
        return None
    return ComparisonOut(institutions=names, aspects=aspects, data=data)


def sentiment_distribution(df: pd.DataFrame | None = None) -> dict[str, int]:
    frame = df if df is not None else _frame()
    counts = frame["sentiment"].value_counts()
    return {s: int(counts.get(s, 0)) for s in _SENTIMENTS}
