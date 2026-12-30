"""Supabase client factory.

Returns None when credentials are missing so the API still runs against the
local CSV dataset (useful for development and tests).
"""

from functools import lru_cache

from supabase import Client, create_client

from app.config import settings


@lru_cache
def get_supabase() -> Client | None:
    if not settings.supabase_enabled:
        return None
    return create_client(settings.supabase_url, settings.supabase_key)


def supabase_ready() -> bool:
    return get_supabase() is not None
