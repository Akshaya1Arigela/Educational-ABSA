"""FastAPI application entry point: `uvicorn app.main:app --reload`."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import supabase_ready
from app.ml.predictor import get_predictor
from app.routers import analysis, auth, reviews
from app.schemas import HealthOut
from app.services import analytics


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Warm the dataset and the ML predictor at startup.
    analytics.dataset_rows()
    get_predictor()
    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "Aspect-Based Sentiment Analysis for educational institutions "
        "(Bi-LSTM / BERT) with Supabase-backed auth and data."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(analysis.router)
app.include_router(reviews.router)


@app.get("/health", response_model=HealthOut, tags=["meta"])
def health() -> HealthOut:
    return HealthOut(
        status="ok",
        database="supabase" if supabase_ready() else "local-csv",
        model=get_predictor().name,
        dataset_rows=analytics.dataset_rows(),
    )


@app.get("/", tags=["meta"])
def root() -> dict:
    return {
        "name": settings.app_name,
        "docs": "/docs",
        "health": "/health",
    }
