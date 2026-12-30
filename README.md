# EduConnect

**EduConnect — Aspect-Based Sentiment Analysis (ABSA) for Educational Institutions using Deep Learning (Bi-LSTM & BERT).**

Student reviews are analysed to detect institutional aspects (Faculty, Academics, Placements, Infrastructure,
Hostel, Campus Life, Canteen, Transportation, Fees) and classify the sentiment attached to each aspect as
**Positive / Negative / Neutral**.

## Repository structure

```
Educational-ABSA/
│
├── frontend/                 # React + Vite dashboard (EduConnect UI)
│   └── src/
│       ├── api/              # Axios API client
│       ├── components/       # Reusable UI (charts, tables, navbar)
│       ├── context/          # Auth context
│       ├── pages/            # Login, Register, Dashboard, Compare, Analyse
│       └── styles/           # Global CSS
│
├── backend/                  # FastAPI + Python
│   └── app/
│       ├── routers/          # auth, institutions, reviews, analysis, compare
│       ├── ml/               # Bi-LSTM & BERT inference + lexicon fallback
│       ├── services/         # Supabase / analytics services
│       ├── config.py         # Settings from .env
│       ├── database.py       # Supabase client
│       └── main.py           # App entry point
│
├── data/                     # Dataset (aspect dictionary + 5000 synthetic reviews)
├── models/                   # Trained ML model artefacts
├── notebooks/                # ML experimentation + training scripts
├── docs/                     # Documentation (Supabase schema, API, roadmap)
├── tests/                    # Pytest suite
│
├── .gitignore
├── README.md
├── requirements.txt              # runtime + tests
└── requirements-train.txt        # optional ML training extras (torch, transformers)
```

## Quick start

### 1. Backend

Requires **Python 3.14** (or 3.11+). All pinned packages install as prebuilt
wheels — no compiler needed.

```bash
cd Educational-ABSA
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp backend/.env.example backend/.env   # fill in Supabase keys
cd backend
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs

### 2. Frontend

```bash
cd Educational-ABSA/frontend
npm install
npm run dev                         # http://localhost:5173
```

### 3. Database (Supabase)

See [docs/supabase_setup.md](docs/supabase_setup.md) — run
[docs/supabase_schema.sql](docs/supabase_schema.sql) in the Supabase SQL editor, then
seed with `python backend/app/services/seed.py`.

## Features

- **EduConnect overview** — KPIs, aspect leaderboard, sentiment donut, top institutions
- User registration and login (Supabase Auth, JWT verified by FastAPI)
- Single-institution analysis: search, radar profile, stacked bars, scored aspect table
- Comparison of two or three institutions: radar overlay + sentiment heatmap + leader badges
- Submit an individual review → aspect-level sentiment with confidence meters
- Pluggable models: **Bi-LSTM**, **BERT**, with a deterministic lexicon fallback so the
  app runs before the models are trained## Model training

```bash
pip install -r requirements-train.txt   # torch + transformers (~2 GB, optional)
python notebooks/train_bilstm.py --epochs 10
python notebooks/train_bert.py    --epochs 3
```

Checkpoints are written to `models/`. Evaluation reports (accuracy, precision, recall,
F1, confusion matrix) are saved to `docs/metrics/`.

## Further steps (roadmap)

1. Train and compare Bi-LSTM vs BERT, record metrics in `docs/metrics/`
2. Load real reviews and de-duplicate the synthetic templates
3. Real-time review collection (scraping / public review APIs)
4. Multilingual sentiment analysis (IndicBERT / translation layer)
5. Explainable AI — attention visualisation and LIME/SHAP word attributions
6. Recommendation engine (similar institutions, best-fit ranking)
7. Cloud deployment — Render/Fly.io for FastAPI, Vercel for frontend, Supabase for data

See [docs/roadmap.md](docs/roadmap.md) for the detailed plan.
