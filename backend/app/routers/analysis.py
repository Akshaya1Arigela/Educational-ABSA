"""Institution listing and analysis endpoints."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas import AspectSentiment, ComparisonOut, InstitutionAnalysis, InstitutionOut
from app.services import analytics

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.get("/institutions", response_model=list[InstitutionOut])
def institutions(q: str | None = Query(default=None), limit: int = Query(default=50, ge=1, le=200)):
    return analytics.list_institutions(query=q, limit=limit)


@router.get("/aspects", response_model=list[AspectSentiment])
def aspects():
    """Aspect dictionary with dataset-wide sentiment distribution."""
    import pandas as pd

    df = analytics._frame()
    rows = []
    for aspect in df["aspect"].unique():
        group = df[df["aspect"] == aspect]
        rows.append(analytics._row_for(str(aspect), group))
    return rows


@router.get("/stats")
def stats():
    """Dataset-wide KPIs for the overview page."""
    df = analytics._frame()
    dist = analytics.sentiment_distribution()
    total = sum(dist.values()) or 1
    return {
        "total_reviews": int(len(df)),
        "institutions": int(df["institution_id"].nunique()),
        "aspects": int(df["aspect"].nunique()),
        "states": int(df["state"].nunique()) if "state" in df else None,
        "sentiment": {
            **dist,
            "positive_pct": round(dist["Positive"] * 100 / total, 1),
            "negative_pct": round(dist["Negative"] * 100 / total, 1),
            "neutral_pct": round(dist["Neutral"] * 100 / total, 1),
        },
        "model": __import__("app.ml.predictor", fromlist=["get_predictor"]).get_predictor().name,
    }


@router.get("/{institution_id}", response_model=InstitutionAnalysis)
def analyse(institution_id: str):
    result = analytics.analyse_institution(institution_id)
    if result is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Institution '{institution_id}' not found.")
    return result


@router.get("/compare/{institution_ids}", response_model=ComparisonOut)
def compare(institution_ids: str):
    """Compare 2-3 institutions: `/analysis/compare/I057,I058,I059`."""
    ids = [i.strip() for i in institution_ids.split(",") if i.strip()]
    if not 2 <= len(ids) <= 3:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST, "Provide exactly two or three institution ids."
        )
    result = analytics.compare_institutions(ids)
    if result is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No data for one or more institutions.")
    return result
