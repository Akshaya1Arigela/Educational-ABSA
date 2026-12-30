"""Free-text review submission and model inference."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.database import get_supabase
from app.ml import predict_review
from app.schemas import ReviewIn, ReviewPredictionOut
from app.security import current_user

router = APIRouter(prefix="/reviews", tags=["reviews"])


@router.post("/predict", response_model=ReviewPredictionOut)
def predict(payload: ReviewIn) -> ReviewPredictionOut:
    if len(payload.text.strip()) < 3:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Review text is too short.")
    model_name, predictions = predict_review(payload.text)
    return ReviewPredictionOut(text=payload.text, model=model_name, predictions=predictions)


@router.post("/submit", response_model=ReviewPredictionOut)
def submit(
    payload: ReviewIn,
    user: dict = Depends(current_user),
) -> ReviewPredictionOut:
    """Predict and persist a user review (Supabase `reviews` table)."""
    model_name, predictions = predict_review(payload.text)

    client = get_supabase()
    if client is not None:
        client.table("reviews").insert(
            {
                "user_id": user.get("sub"),
                "institution_id": payload.institution_id,
                "review_text": payload.text,
                "is_synthetic": False,
                "predictions": [p.model_dump() for p in predictions],
            }
        ).execute()

    return ReviewPredictionOut(text=payload.text, model=model_name, predictions=predictions)
