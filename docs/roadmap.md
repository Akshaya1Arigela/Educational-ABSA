# Roadmap — next steps

## Stage 1 · Finish the core (week 1)

- [ ] Create the Supabase project, run [`supabase_schema.sql`](supabase_schema.sql), seed the data
- [ ] Fill `backend/.env` and verify `/health` reports `database: supabase`
- [ ] Build the frontend pages against the running API
- [ ] Add pytest coverage for auth, analysis and prediction endpoints

## Stage 2 · Model training (week 2–3)

- [ ] `python notebooks/train_bilstm.py --epochs 10` → `models/bilstm/`
- [ ] `python notebooks/train_bert.py --epochs 3` → `models/bert/`
      (start with `distilbert-base-uncased`; move to `bert-base-uncased` / `bert-base-multilingual` later)
- [ ] Log accuracy, precision, recall, F1 and confusion matrix to `docs/metrics/`
- [ ] Add a notebook section comparing Bi-LSTM vs BERT (tables + plots for the report)
- [ ] Switch `ACTIVE_MODEL=bilstm|bert` in `backend/.env` once a checkpoint beats the lexicon

**Class imbalance:** the dataset is roughly balanced across
Positive/Negative/Neutral, but per-aspect counts differ — use
`class_weight` (Bi-LSTM) or weighted loss / focal loss (BERT) and report
macro-F1 as the headline metric.

## Stage 3 · Data quality (week 3)

- [ ] De-duplicate template reviews (`review_text` repeats by design in the synthetic set)
- [ ] Collect real reviews (public review sites, Google reviews, surveys) —
      respect each site's terms and anonymise users
- [ ] Add a `real_reviews` source flag alongside `is_synthetic` so the dashboard can filter

## Stage 4 · Dashboard polish (week 4)

- [ ] Heatmap of aspect × sentiment across institutions
- [ ] Trend over time (`created_at`) once real reviews arrive
- [ ] Export analysis as CSV / PDF for the project report
- [ ] Loading / error states and pagination for the comparison view

## Stage 5 · Advanced features

- [ ] **Explainable AI** — attention weights, LIME/SHAP word attributions, show *why* a
      sentiment was predicted
- [ ] **Multilingual** — IndicBERT or an mBERT fine-tune for Telugu/Hindi reviews
- [ ] **Recommendations** — rank institutions by a user's priority aspects
- [ ] **Real-time collection** — scheduled ingestion job writing to `reviews`
- [ ] **Guardrails** — profanity/spam filter, rate limiting on `/reviews/predict`

## Stage 6 · Deployment

| Piece | Suggested host |
|---|---|
| FastAPI | Render / Fly.io / Railway (`uvicorn app.main:app --host 0.0.0.0`) |
| React | Vercel / Netlify (`npm run build` → `frontend/dist`) |
| DB + Auth | Supabase (managed) |
| Model files | Hugging Face Hub or S3/Supabase Storage |

Add CI (GitHub Actions: `pytest` + `npm run build`), a `Dockerfile` per service,
and CORS updates for the production frontend URL.
