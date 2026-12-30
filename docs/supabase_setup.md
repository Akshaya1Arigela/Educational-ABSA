# Supabase setup

The backend uses **Supabase** for auth (GoTrue) and Postgres storage. It degrades
gracefully: without credentials the API still answers from the local CSV dataset
with the lexicon predictor, so you can develop before creating an account.

## 1. Create a project

1. Go to <https://supabase.com/dashboard> → **New project**.
2. Pick a name/region, save the generated **database password**.
3. Open **Project Settings → API** and copy:
   - `Project URL` → `SUPABASE_URL`
   - `anon public` key → `SUPABASE_KEY`
   - `JWT Secret` → `SUPABASE_JWT_SECRET`

## 2. Create the schema

Open **SQL Editor → New query**, paste
[`supabase_schema.sql`](supabase_schema.sql) and click **Run**. This creates
`institutions`, `aspects`, `reviews`, `sentiment_results`, `profiles`, the
signup trigger and the row-level-security policies.

## 3. Configure the backend

```bash
cd Educational-ABSA/backend
cp .env.example .env
# edit .env with your URL, anon key and JWT secret
```

## 4. Seed the data

```bash
cd Educational-ABSA/backend
python -m app.services.seed
```

Loads 160 institutions, 9 aspects and 5000 reviews. Re-runnable (upserts).

> Tip: use the **service role** key for seeding and the **anon** key at runtime,
> or keep the service key only in `.env` — it is never shipped to the frontend.

## 5. Auth settings

For a smooth demo, set **Authentication → Providers → Email → Confirm email**
*off* (auto-confirm). If you leave it on, `/auth/register` returns
`201 Created` asking the user to confirm first.

## 6. Verify

```bash
curl http://localhost:8000/health
# {"status":"ok","database":"supabase","model":"lexicon","dataset_rows":5000}
```

## Tables used by the API

| Table | Used for |
|---|---|
| `institutions` | Institution search / comparison reference |
| `aspects` | Aspect dictionary (A01–A09) |
| `reviews` | Dataset rows + user-submitted reviews |
| `sentiment_results` | Per-(review, aspect) model outputs |
| `profiles` | Auto-created on signup (trigger) |
