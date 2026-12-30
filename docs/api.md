# API reference

Base URL: `http://localhost:8000` · Interactive docs: `/docs`

All `/reviews/submit` calls require `Authorization: Bearer <access_token>`.

## Meta

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Status, DB mode, active model, dataset rows |
| GET | `/` | Service info |

## Auth

| Method | Path | Body | Returns |
|---|---|---|---|
| POST | `/auth/register` | `{email, password, full_name?}` | `{access_token, user}` |
| POST | `/auth/login` | `{email, password}` | `{access_token, user}` |
| POST | `/auth/logout` | – | `204` (client discards token) |

## Analysis

| Method | Path | Description |
|---|---|---|
| GET | `/analysis/institutions?q=&limit=50` | Institution search |
| GET | `/analysis/aspects` | Dataset-wide aspect sentiment rows |
| GET | `/analysis/{institution_id}` | Single-institution analysis (`I057`) |
| GET | `/analysis/compare/I057,I058` | 2–3 institution comparison |

### `GET /analysis/{institution_id}` response

```json
{
  "institution_id": "I057",
  "institution_name": "Malla Reddy University",
  "state": "Telangana",
  "total_reviews": 43,
  "overall": {"aspect": "Overall", "total": 43, "positive": 18, "negative": 15,
               "neutral": 10, "positive_pct": 41.9, "negative_pct": 34.9,
               "neutral_pct": 23.3, "dominant": "Positive"},
  "aspects": [ { "aspect": "Faculty", "...": "..." } ]
}
```

## Reviews

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/reviews/predict` | no | Aspect-level sentiment for free text |
| POST | `/reviews/submit` | yes | Predict + persist to Supabase |

```bash
curl -X POST http://localhost:8000/reviews/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"The faculty are supportive but the hostel rooms need maintenance."}'
```

```json
{
  "text": "The faculty are supportive but the hostel rooms need maintenance.",
  "model": "lexicon",
  "predictions": [
    {"aspect": "Faculty", "sentiment": "Positive", "confidence": 0.74, "matched_terms": ["supportive"]},
    {"aspect": "Hostel",  "sentiment": "Negative", "confidence": 0.74, "matched_terms": ["maintenance"]}
  ]
}
```
