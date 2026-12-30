-- =====================================================================
-- Educational-ABSA : Supabase (Postgres) schema
-- Run this in the Supabase SQL editor (Dashboard -> SQL Editor -> New).
-- Docs: docs/supabase_setup.md
-- =====================================================================

create extension if not exists "pgcrypto";

-- ---------------------- institutions ----------------------
create table if not exists public.institutions (
  id                 text primary key,           -- e.g. I057
  name               text not null,
  state              text,
  institution_group  text,
  created_at         timestamptz default now()
);

-- ---------------------- aspects ----------------------------
create table if not exists public.aspects (
  id           text primary key,                 -- A01 ... A09
  aspect       text not null unique,
  description  text
);

-- ---------------------- reviews ----------------------------
create table if not exists public.reviews (
  id             bigserial primary key,
  user_id        uuid references auth.users(id) on delete set null,
  institution_id text references public.institutions(id) on delete set null,
  review_text    text not null,
  aspect         text,                            -- for single-aspect dataset rows
  sentiment      text check (sentiment in ('Positive','Negative','Neutral')),
  is_synthetic   boolean not null default false,
  predictions    jsonb,                           -- [{aspect, sentiment, confidence}]
  created_at     timestamptz default now()
);

create index if not exists reviews_institution_idx on public.reviews(institution_id);
create index if not exists reviews_aspect_idx on public.reviews(aspect);

-- ---------------------- sentiment results -------------------
create table if not exists public.sentiment_results (
  id          bigserial primary key,
  review_id   bigint references public.reviews(id) on delete cascade,
  model       text not null,                      -- bilstm | bert | lexicon
  aspect      text not null,
  sentiment   text not null check (sentiment in ('Positive','Negative','Neutral')),
  confidence  numeric(4,3),
  created_at  timestamptz default now()
);

create index if not exists sentiment_results_review_idx on public.sentiment_results(review_id);

-- ---------------------- profiles ----------------------------
create table if not exists public.profiles (
  id          uuid primary key references auth.users(id) on delete cascade,
  full_name   text,
  created_at  timestamptz default now()
);

-- auto-create a profile when a user signs up
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, full_name)
  values (new.id, new.raw_user_meta_data->>'full_name')
  on conflict (id) do nothing;
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- ---------------------- RLS -------------------------------
alter table public.institutions     enable row level security;
alter table public.aspects          enable row level security;
alter table public.reviews          enable row level security;
alter table public.sentiment_results enable row level security;
alter table public.profiles         enable row level security;

-- read-only reference data for everyone
drop policy if exists "institutions readable" on public.institutions;
create policy "institutions readable" on public.institutions
  for select using (true);

drop policy if exists "aspects readable" on public.aspects;
create policy "aspects readable" on public.aspects
  for select using (true);

-- reviews: public read of synthetic data, users manage their own rows
drop policy if exists "reviews readable" on public.reviews;
create policy "reviews readable" on public.reviews
  for select using (true);

drop policy if exists "users insert own reviews" on public.reviews;
create policy "users insert own reviews" on public.reviews
  for insert with check (auth.uid() = user_id);

drop policy if exists "users update own reviews" on public.reviews;
create policy "users update own reviews" on public.reviews
  for update using (auth.uid() = user_id);

drop policy if exists "sentiment results readable" on public.sentiment_results;
create policy "sentiment results readable" on public.sentiment_results
  for select using (true);

-- profiles: owner-only
drop policy if exists "profiles readable" on public.profiles;
create policy "profiles readable" on public.profiles
  for select using (auth.uid() = id);

drop policy if exists "profiles upsert own" on public.profiles;
create policy "profiles upsert own" on public.profiles
  for insert with check (auth.uid() = id);

drop policy if exists "profiles update own" on public.profiles;
create policy "profiles update own" on public.profiles
  for update using (auth.uid() = id);
