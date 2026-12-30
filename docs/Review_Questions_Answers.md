# EduConnect — External Review: Questions & Answers

Prepared from the actual project state (dataset, trained model, metrics, code).
45 questions in 8 sections. Answers are written to be *spoken* in a viva.

---

## Section 1 — Conceptual (ABSA fundamentals)

**Q1. What is sentiment analysis?**
Sentiment analysis is NLP that detects the opinion polarity in text — Positive,
Negative or Neutral. It goes from unstructured reviews to a machine-readable score.

**Q2. What is Aspect-Based Sentiment Analysis (ABSA)? How is it different?**
Ordinary sentiment analysis gives ONE label for a whole review. ABSA breaks the
review into *aspects* (faculty, fees, hostel, placement…) and predicts sentiment
**separately for each aspect**. "Great teaching but dirty hostel" → Faculty=Positive,
Hostel=Negative — one review, multiple aspect-level opinions.

**Q3. Why is ABSA useful for educational institutions?**
A single overall star hides *what* students like or dislike. Aspect scores tell a
college exactly which department to fix: strong faculty marks but poor canteen —
actionable, department-wise feedback rather than one vague rating.

**Q4. What do you classify — how many classes and why?**
Three classes: Positive, Negative, Neutral. Three-way polarity is the standard
ABSA convention and matches the dataset labels; 5-way (very negative … very
positive) adds granularity but needs more data and doesn't change decisions.

**Q5. What is an 'aspect' in your project?**
An aspect is a reviewable facet of campus life. You have 9: Faculty, Academics,
Placements, Infrastructure, Hostel, Campus Life, Canteen, Transportation, Fees —
taken from `data/absa_aspect_dictionary.csv`, which also carries keywords per aspect.

**Q6. How does your system decide WHICH aspects a review talks about?**
Two ways. (1) The 9 aspects are always predicted (a full aspect profile per review).
(2) For each aspect the system scores only the clause that mentions it — sentences
are split on `. ; ! ?` and conjunctions, and each aspect is matched against its
keyword list from the dictionary. The `matched_terms` field shows the evidence.

**Q7. Why score clause-by-clause instead of the whole review?**
Whole-review scoring averages opposite opinions and can mark a mixed review as
Neutral. Clause-scoping keeps opinions local to the aspect: in "great teaching but
dirty hostel", "great" never leaks into the Hostel score.

**Q8. Walk through the pipeline for one submitted review.**
Text → aspect keywords locate the relevant clause → for each of the 9 aspects the
active model (Bi-LSTM / BERT / lexicon) scores that aspect–text pair → 3-class
logits → label + confidence + matched terms → JSON to the frontend → charts/table
rendered; optionally stored in Supabase `reviews` + `sentiment_results`.

---

## Section 2 — Data

**Q9. Describe your dataset.**
5,000 synthetic student reviews over 72 institutions across 21 states, 9 aspects.
Columns include institution, state, aspect, review_text, sentiment. Aspect
dictionary: 9 aspects with keyword lists.

**Q10. Is the data balanced? What is class imbalance and how do you handle it?**
Positive 51.0%, Negative 29.4%, Neutral 19.6% — moderately imbalanced. It's handled
by (1) stratified splits so every class appears in train/test, and (2) reporting
**macro-F1** (unweighted class average) instead of relying on accuracy alone.

**Q11. Why synthetic data? What's the limitation?**
Real education reviews weren't available as a labelled ABSA corpus; a templated
generator guarantees clean aspect–sentiment labels for training and demos. The
trade-off: templates are regular, so metrics are optimistic — real student slang,
typos and sarcasm will lower scores. Future work: scrape real reviews (with consent)
and augment with paraphrasing.

**Q12. What EDA did you perform?**
`notebooks/eda.py` prints class balance, rows per aspect and institution stats and
saves `docs/metrics/eda_overview.png` — two plots: overall sentiment distribution
and aspect × sentiment stacked bars.

---

## Section 3 — Models & ML

**Q13. What models exist in the project?**
Three tiers: a **rule-based lexicon** fallback (always available, no dependencies),
a trained **Bi-LSTM** (primary, checkpoint in `models/bilstm`), and a **BERT**
fine-tuning script (higher-capacity option, `notebooks/train_bert.py`). Resolution
is controlled by `ACTIVE_MODEL` in `.env`.

**Q14. Explain the lexicon approach.**
Five dictionaries: aspect keywords, positive words, negative words, negators
("not", "never", "hardly"…), intensifiers ("very", "extremely"…) and neutral
markers. Within an aspect's clause: base polarity from ± words, negator flips it,
intensifiers scale the magnitude, and a sigmoid maps the score to [0,1]
confidence. It's interpretable and dependency-free — the safety net when no model
is configured.

**Q15. What is a Bi-LSTM and why bidirectional?**
An LSTM reads sequences and keeps long-range context via gates. Bidirectional means
two passes — forward and backward — so a word's representation uses both its left
*and* right context ("not … good" resolved correctly). Architecture: Embedding(128,
padding_idx=0) → 2-layer Bi-LSTM(128 hidden each direction) → dropout 0.3 →
Linear(256 → 3 logits).

**Q16. What is BERT and why fine-tune it?**
BERT = Transformer with masked-language pretraining on huge text corpora, so it
already understands grammar and meaning. Fine-tuning just adds a 3-class head and
updates all weights on your labelled data — transfer learning. It captures context
polysemy (e.g. "sick facilities" as slang) that a small LSTM can't.

**Q17. Bi-LSTM vs BERT — key differences.**
Bi-LSTM: sequential, small (~2–5M params), trains fast on CPU, needs modest data.
BERT: attention-based parallel encoding, 110M params, deeper language understanding,
but ~10–50× slower to train and needs a GPU for sensible runtime. Rule of thumb:
small/templated data → Bi-LSTM competitive; large noisy data → BERT wins.

**Q18. How was the model trained?**
80/20 stratified train/test split (`random_state=42`), cross-entropy loss, Adam
optimizer, padded sequences with attention mask (packed sequences skip padding),
batch training, N epochs with per-epoch validation. Labels are fixed-ordered
[Negative, Neutral, Positive] so index → label mapping is stable.

**Q19. What are your results? Why 100% accuracy — isn't that suspicious?**
Bi-LSTM: **accuracy 1.000, macro-F1 1.000**, per-class P/R/F1 all 1.00, perfect
diagonal confusion matrix (294/196/510 on the 1,000-row test set). Honest answer:
the synthetic data is templated and highly separable, so near-ceiling scores are
expected — this measures that the *pipeline learns the mapping correctly*, not that
it would score 100% on real reviews. On real data expect mid-90s at best; the same
harness (same split, metrics, confusion matrix) reports it faithfully.

**Q20. Which evaluation metrics do you use and why not just accuracy?**
Precision, recall, F1 per class + macro/weighted averages + confusion matrix
(`docs/metrics/bilstm_metrics.json`). With 51/29/20 imbalance, a model predicting
only "Positive" would score 51% accuracy while being useless — macro-F1 exposes
that because every class counts equally.

**Q21. What is macro vs weighted F1?**
Macro = unweighted mean of per-class F1 (treats the rare Neutral class as important
as Positive). Weighted = mean weighted by class support (reflects overall
performance). Reporting both guards against majority-class bias.

**Q22. How does inference resolution work at runtime?**
`get_predictor()` in `ml/predictor.py` resolves in order: `ACTIVE_MODEL=bert` →
load `models/bert`; `bilstm` → load `models/bilstm` checkpoint + tokenizer; anything
else → lexicon. The chosen model name is surfaced by `/health` (currently
`"model":"lexicon"` when no checkpoint is selected) so ops can verify at a glance.

**Q23. When is the model loaded — per request?**
Once at **startup** via FastAPI's lifespan handler (warmup loads the dataset and
predictor), then reused for every request — no per-request load latency.

**Q24. What is overfitting and how do you address it?**
Memorizing training data, failing on new data. Countermeasures in the project:
dropout 0.3 in the Bi-LSTM, weight sharing via pretrained BERT, held-out test set
never seen in training; further options: early stopping, data augmentation, k-fold.

**Q25. What do embedding, padding_idx and attention mask mean?**
Embedding: token id → dense 128-dim vector (learned semantics). `padding_idx=0`:
the pad vector stays zero so padding never votes. Attention mask: tells the model
which positions are real tokens so packed LSTM states ignore pads.

---

## Section 4 — Backend (FastAPI)

**Q26. Why FastAPI?**
Auto OpenAPI docs at `/docs`, Pydantic request/response validation, async speed,
type-hint driven, first-class uvicorn serving — the modern Python standard for APIs.

**Q27. How is the backend organized?**
`app/main.py` (app, CORS, lifespan, `/health`) + routers — `auth`, `analysis`,
`reviews` — + `services/analytics.py` (pandas aggregations over the CSV),
`services/seed.py` (Supabase seeding), `ml/` (predictor, lexicon, bilstm),
`schemas.py` (Pydantic models), `config.py` (settings), `database.py` (Supabase).

**Q28. List your main endpoints.**
| Endpoint | Method | Purpose |
|---|---|---|
| `/health` | GET | status, DB mode, active model, dataset rows |
| `/analysis/stats` | GET | KPI card numbers (5000 reviews, 72 institutions…) |
| `/analysis/institutions` | GET | institution leaderboard, search/limit |
| `/analysis/aspects` | GET | per-aspect aggregates dataset-wide |
| `/analysis/{institution_id}` | GET | one institution + 9-aspect profile |
| `/analysis/compare/{ids}` | GET | multi-institution comparison |
| `/reviews/predict` | POST | live ABSA prediction for free text |
| `/reviews/submit` | POST | store a review (needs Supabase) |
| `/auth/register`, `/auth/login` | POST | Supabase GoTrue signup/login |

**Q29. Why must `/analysis/stats` be declared before `/{institution_id}`?**
Route order matters in FastAPI — a path parameter route matches greedily, so
`/stats` would be swallowed by `/{institution_id}` and return 404/500. Static
literal routes must come first.

**Q30. What is CORS and why did you need it?**
Browsers block cross-origin XHR for security. The React dev server (:5173) calls
the API (:8000), so the backend must *opt in* via `Access-Control-Allow-Origin` —
configured with an explicit allowlist (`http://localhost:5173`, `127.0.0.1:5173`)
rather than `*`, with credentials allowed. Vite's proxy also forwards `/auth`,
`/analysis`, `/reviews`, `/health`.

**Q31. What is Pydantic used for?**
Typed request/response models: automatic validation (400 on bad payload), coercion,
serialization, and self-documenting OpenAPI schemas — `ReviewIn` enforces
`min_length=3, max_length=2000` on review text.

**Q32. How does analytics compute the dashboards?**
pandas on the CSV: `groupby` + `value_counts`/`unshare` pivots, normalized shares,
net score = %positive − %negative, sorted leaderboards, top-institution ranking —
cached by function, computed once per process.

---

## Section 5 — Frontend (React + Vite)

**Q33. Why React and Vite?**
React: component model, state-driven re-render, huge ecosystem (Recharts, router).
Vite: instant dev server via native ES modules, fast HMR, optimized production
build (`npm run build` → static `dist/`).

**Q34. What pages/routes exist and how is access controlled?**
`/overview` (KPIs + charts), `/` dashboard (search + institution deep-dive),
`/compare` (radar overlay + heatmap + leaders), `/analyze` (live prediction with
confidence meters), `/login`, `/register`. A `RequireAuth` wrapper redirects
logged-out users to `/login`.

**Q35. How is authentication state handled client-side?**
`AuthContext` (React Context) holds the user; on login it persists
`absa_token` + `absa_user` in localStorage. An axios request interceptor attaches
`Authorization: Bearer <token>` to every call; a response interceptor clears the
session on 401.

**Q36. What visualizations are used and why those?**
Donut (overall polarity), stacked bars (aspect × sentiment), radar (multi-aspect
institution profile — good for comparing shapes), heatmap grid (institution ×
aspect comparison), horizontal bars (leaderboards), sentiment bars + confidence
meters for live predictions.

**Q37. How does the frontend reach the backend?**
`API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'` via axios;
in dev, Vite proxies prefixed paths. Environment-driven, so production only needs
`VITE_API_URL` set at build time.

---

## Section 6 — Database, Auth, Security

**Q38. Why Supabase?**
Hosted Postgres + Auth (GoTrue) + Row Level Security on the free tier — no separate
backend to maintain, and auth is industry-standard OAuth2/JWT. The app degrades
gracefully: without credentials everything except login/submit still runs on the
local CSV (auth routes return 503).

**Q39. What's in the schema?** (`docs/supabase_schema.sql`)
`institutions` (72), `aspects` (9), `reviews` (user submissions), `sentiment_results`
(per-review aspect predictions), `profiles` (auth mirror, auto-created by a signup
trigger). FKs link results → reviews → institutions; indexes on institution_id and
created_at.

**Q40. What is Row Level Security and why enable it?**
Postgres policies executed per-request: even with the anon key, a client can only
read public data and write its *own* rows — security lives in the DB, not in app
code. The signup trigger auto-inserts a profile row on new users.

**Q41. Explain your login flow end-to-end.**
Frontend POSTs email/password → backend calls Supabase GoTrue
`/auth/v1/token?grant_type=password` server-side (keys never reach the browser) →
returns access token + user → frontend stores token → every later request carries
`Authorization: Bearer …` → 401 clears the session.

**Q42. What security measures are in place?**
Secrets only in `backend/.env` (gitignored); CORS origin allowlist; server-side
Pydantic validation; JWTs issued/validated by Supabase (bcrypt hashing there, never
hand-rolled); password never logged; error messages don't leak internals; RLS
protects the data layer.

---

## Section 7 — Testing, Execution, Deployment

**Q43. What tests exist?**
12 pytest tests: 8 API (`tests/test_api.py` — health, stats, institutions, aspects,
compare, predict contracts) and 4 ML (`tests/test_ml.py` — lexicon rules: negation,
clause-scoping, confidence bounds, label-set). Run: `python -m pytest tests -q` →
**12 passed**. TestClient from FastAPI — no server needed.

**Q44. How do you run the project?**
Terminal 1: activate venv → `python -m uvicorn app.main:app --reload --port 8000
--app-dir backend`; Terminal 2: `cd frontend && npm run dev` → open :5173.
Checks: `/health` returns status ok, dashboard renders 5,000 reviews.

**Q45. Deployment plan / limitations / future work?**
Plan: frontend → static host (Vercel/Netlify), backend → Python host
(Render/Railway) or containerize with uvicorn behind gunicorn; set `VITE_API_URL`.
Limitations: synthetic data, CPU-only training (BERT incomplete), no real-time
feedback loop. Future: finish BERT training, XAI (LIME/SHAP attention highlights),
real-review ingestion, multilingual models (IndicBERT), recommendation of weakest
aspect per institution, email reports to administrators.

---

## Rapid-fire (short answers)

- **Best accuracy so far?** 100% macro-F1 on the held-out test set (Bi-LSTM);
  synthetic templated data — caveat stated.
- **Which model is running now?** Whatever `ACTIVE_MODEL` resolves to; `/health`
  reports it (lexicon when no checkpoint configured).
- **Mixed-sentiment review?** Handled: clause-scoped scoring gives each aspect its
  own label from its own clause.
- **Negation?** Negator list flips the clause polarity ("not good" → Negative).
- **Why not 5 classes?** Standard 3-class ABSA convention; dataset labels are 3.
- **What is an epoch / batch?** One epoch = one pass over all training data;
  batch = samples per gradient update.
- **Softmax/argmax?** Softmax turns 3 logits into probabilities; argmax picks the
  winning class; max probability = the confidence shown in the UI.
- **Who uses this?** College administrators (weakest-aspect dashboards), students
  (compare institutions), researchers (ABSA experimentation).
- **Biggest technical challenge?** Clause-level aspect scoping so opposite opinions
  in one sentence don't contaminate each other's scores.
- **How would real-world scores differ?** Lower — real text is noisy; the harness
  would report it honestly via the same metrics.
