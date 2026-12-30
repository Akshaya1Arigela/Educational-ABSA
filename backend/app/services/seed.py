"""Seed Supabase with institutions, aspects and the 5000-row review dataset.

Run from the backend directory:

    cd backend
    python -m app.services.seed

or directly:

    python backend/app/services/seed.py
"""

from __future__ import annotations

import sys
from pathlib import Path

if __package__ in (None, ""):  # direct script execution
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd

from app.config import settings
from app.database import get_supabase

BATCH = 500


def _batches(frame: pd.DataFrame, size: int = BATCH):
    for start in range(0, len(frame), size):
        yield frame.iloc[start : start + size]


def seed() -> dict[str, int]:
    client = get_supabase()
    if client is None:
        raise SystemExit(
            "Supabase is not configured. Fill backend/.env first "
            "(copy backend/.env.example)."
        )

    reviews = pd.read_csv(settings.dataset_path)
    aspects = pd.read_csv(settings.aspect_path)

    institutions = (
        reviews[["institution_id", "institution_name", "state", "institution_group"]]
        .drop_duplicates(subset=["institution_id"])
        .rename(
            columns={
                "institution_id": "id",
                "institution_name": "name",
                "institution_group": "institution_group",
            }
        )
    )

    inst_rows = institutions.to_dict("records")
    for start in range(0, len(inst_rows), BATCH):
        client.table("institutions").upsert(
            inst_rows[start : start + BATCH], on_conflict="id"
        ).execute()

    client.table("aspects").upsert(
        aspects.rename(columns={"aspect_id": "id"}).to_dict("records"),
        on_conflict="id",
    ).execute()

    review_rows = (
        reviews[["review_id", "institution_id", "review_text", "aspect", "sentiment"]]
        .rename(columns={"review_id": "id"})
        .assign(is_synthetic=True)
        .to_dict("records")
    )
    for chunk in _batches(pd.DataFrame(review_rows)):
        client.table("reviews").upsert(chunk, on_conflict="id").execute()

    result = {
        "institutions": len(inst_rows),
        "aspects": len(aspects),
        "reviews": len(review_rows),
    }
    print(f"Seeded Supabase: {result}")
    return result


if __name__ == "__main__":
    seed()
