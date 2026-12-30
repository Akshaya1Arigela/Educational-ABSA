"""Pydantic request/response models."""

from typing import Literal

from pydantic import BaseModel, EmailStr, Field

Sentiment = Literal["Positive", "Negative", "Neutral"]

ASPECTS = [
    "Faculty",
    "Academics",
    "Placements",
    "Infrastructure",
    "Hostel",
    "Campus Life",
    "Canteen",
    "Transportation",
    "Fees",
]


# ---------- Auth ----------
class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)
    full_name: str | None = None


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class AuthOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


# ---------- Institutions / analysis ----------
class InstitutionOut(BaseModel):
    id: str
    name: str
    state: str | None = None
    group: str | None = None
    review_count: int = 0


class AspectSentiment(BaseModel):
    aspect: str
    total: int
    positive: int
    negative: int
    neutral: int
    positive_pct: float
    negative_pct: float
    neutral_pct: float
    dominant: Sentiment


class InstitutionAnalysis(BaseModel):
    institution_id: str
    institution_name: str
    state: str | None = None
    total_reviews: int
    overall: AspectSentiment | None = None
    aspects: list[AspectSentiment]


class ComparisonOut(BaseModel):
    institutions: list[str]
    aspects: list[str]
    data: dict[str, list[AspectSentiment]]  # institution name -> rows


# ---------- Review inference ----------
class ReviewIn(BaseModel):
    text: str = Field(min_length=3, max_length=2000)
    institution_id: str | None = None


class AspectPrediction(BaseModel):
    aspect: str
    sentiment: Sentiment
    confidence: float
    matched_terms: list[str] = []


class ReviewPredictionOut(BaseModel):
    text: str
    model: str
    predictions: list[AspectPrediction]


class HealthOut(BaseModel):
    status: str
    database: str
    model: str
    dataset_rows: int
