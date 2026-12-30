"""Aspect-level sentiment inference.

Resolution order:
1. `bert`    - checkpoint at models/bert/  (transformers AutoModelForSequenceClassification)
2. `bilstm`  - checkpoint at models/bilstm/ (torch state_dict + vocab)
3. `lexicon` - deterministic rule-based fallback (always available)

Every model consumes (review_text, aspect) pairs and returns one of
Positive / Negative / Neutral, matching the training contract in
notebooks/train_bilstm.py and notebooks/train_bert.py.
"""

from __future__ import annotations

import re
from functools import lru_cache

from app.config import settings
from app.ml.lexicon import (
    ASPECT_KEYWORDS,
    INTENSIFIERS,
    NEGATORS,
    NEGATIVE_WORDS,
    NEUTRAL_MARKERS,
    POSITIVE_WORDS,
)
from app.schemas import ASPECTS, AspectPrediction

_TOKEN_RE = re.compile(r"[a-z']+")
_CLAUSE_RE = re.compile(
    r"[.;!?]|,|\b(?:but|and|however|although|though|while|whereas|yet)\b", re.IGNORECASE
)
LABELS = ["Negative", "Neutral", "Positive"]


def _tokens(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())


def detect_aspects(text: str) -> list[str]:
    """Return the aspects explicitly mentioned in the review (dataset order)."""
    lowered = text.lower()
    hits = [
        aspect
        for aspect in ASPECTS
        if any(kw in lowered for kw in ASPECT_KEYWORDS[aspect])
    ]
    return hits or ["Academics"]  # every review is at least about academics


def _aspect_scope(text: str, aspect: str) -> str:
    """Restrict scoring to the clause(s) that actually mention the aspect.

    "Great teaching, but the hostel is dirty" -> Faculty sees the first clause,
    Hostel sees the second, instead of one review-wide score for both.
    """
    clauses = [c.strip() for c in _CLAUSE_RE.split(text) if c and c.strip()]
    keywords = ASPECT_KEYWORDS.get(aspect, [])
    hits = [c for c in clauses if any(kw in c.lower() for kw in keywords)]
    return " ".join(hits) if hits else text


def _score_sentiment(text: str, aspect: str = "") -> tuple[str, float, list[str]]:
    """Negation-aware bag-of-words scoring. Returns (label, confidence, terms)."""
    toks = _tokens(_aspect_scope(text, aspect) if aspect else text)
    score = 0.0
    matched: list[str] = []

    for i, tok in enumerate(toks):
        window = toks[max(0, i - 3) : i]
        negated = any(w in NEGATORS for w in window)
        boosted = 1.5 if any(w in INTENSIFIERS for w in window) else 1.0

        if tok in POSITIVE_WORDS:
            score += 1.0 * boosted * (-1 if negated else 1)
            matched.append(tok)
        elif tok in NEGATIVE_WORDS:
            score -= 1.0 * boosted * (-1 if negated else 1)
            matched.append(tok)
        elif tok in NEUTRAL_MARKERS:
            matched.append(tok)

    if score > 0.4:
        label = "Positive"
    elif score < -0.4:
        label = "Negative"
    else:
        label = "Neutral"

    confidence = min(0.99, 0.5 + abs(score) * 0.12) if label != "Neutral" else 0.55
    return label, round(confidence, 3), matched[:6]


class LexiconPredictor:
    name = "lexicon"

    def predict(self, text: str, aspect: str) -> AspectPrediction:
        label, confidence, terms = _score_sentiment(text, aspect)
        return AspectPrediction(
            aspect=aspect, sentiment=label, confidence=confidence, matched_terms=terms
        )


class TorchPredictor:
    """Wraps a trained (text, aspect) -> sentiment checkpoint."""

    def __init__(self, name: str, model, tokenizer, max_len: int = 128):
        self.name = name
        self.model = model
        self.tokenizer = tokenizer
        self.max_len = max_len

    def predict(self, text: str, aspect: str) -> AspectPrediction:
        import torch

        prompt = f"{aspect}: {text}"
        enc = self.tokenizer(
            prompt,
            truncation=True,
            max_length=self.max_len,
            padding="max_length",
            return_tensors="pt",
        )
        self.model.eval()
        with torch.no_grad():
            logits = self.model(**enc).logits
            probs = torch.softmax(logits, dim=-1)[0]
        idx = int(torch.argmax(probs))
        return AspectPrediction(
            aspect=aspect,
            sentiment=LABELS[idx],
            confidence=round(float(probs[idx]), 3),
            matched_terms=[],
        )


def _load_bert():
    from pathlib import Path

    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    folder = settings.models_dir / "bert"
    config = folder / "config.json"
    if not config.exists():
        return None
    tokenizer = AutoTokenizer.from_pretrained(str(folder))
    model = AutoModelForSequenceClassification.from_pretrained(str(folder))
    return TorchPredictor("bert", model, tokenizer)


def _load_bilstm():
    from pathlib import Path

    import torch
    from transformers import AutoTokenizer

    folder = settings.models_dir / "bilstm"
    weights = folder / "bilstm.pt"
    arch = folder / "arch.json"
    if not weights.exists() or not arch.exists():
        return None

    import json

    from app.ml.bilstm import BiLSTMClassifier

    meta = json.loads(arch.read_text(encoding="utf-8"))
    model = BiLSTMClassifier(
        vocab_size=meta["vocab_size"],
        embed_dim=meta["embed_dim"],
        hidden_dim=meta["hidden_dim"],
        output_dim=meta["output_dim"],
        dropout=meta.get("dropout", 0.3),
    )
    state = torch.load(weights, map_location="cpu")
    model.load_state_dict(state)
    tokenizer = AutoTokenizer.from_pretrained(meta.get("tokenizer", str(folder)))
    return TorchPredictor("bilstm", model, tokenizer)


@lru_cache
def get_predictor():
    """Resolve the best available predictor for `settings.active_model`."""
    wanted = settings.active_model.lower()
    try:
        if wanted == "bert":
            return _load_bert() or LexiconPredictor()
        if wanted == "bilstm":
            return _load_bilstm() or LexiconPredictor()
    except Exception:  # pragma: no cover - graceful degradation
        return LexiconPredictor()
    return LexiconPredictor()


def predict_review(text: str) -> tuple[str, list[AspectPrediction]]:
    """Return (model_name, per-aspect predictions) for a free-text review."""
    predictor = get_predictor()
    aspects = detect_aspects(text)
    return predictor.name, [predictor.predict(text, aspect) for aspect in aspects]
