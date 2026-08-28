import os
from dataclasses import dataclass
from functools import lru_cache
from typing import Mapping

from supabase import Client, create_client


class SupabaseConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class SupabaseSettings:
    url: str
    key: str


def is_supabase_configured(environ: Mapping[str, str] | None = None) -> bool:
    source = os.environ if environ is None else environ
    return bool(source.get("SUPABASE_URL") and _get_supabase_key(source))


def get_supabase_settings(environ: Mapping[str, str] | None = None) -> SupabaseSettings:
    source = os.environ if environ is None else environ
    url = source.get("SUPABASE_URL", "").strip()
    key = _get_supabase_key(source)

    if not url or not key:
        raise SupabaseConfigError("SUPABASE_URL and SUPABASE_KEY must be configured.")

    return SupabaseSettings(url=url, key=key)


@lru_cache
def get_supabase_client() -> Client:
    settings = get_supabase_settings()
    return create_client(settings.url, settings.key)


def _get_supabase_key(source: Mapping[str, str]) -> str:
    return (source.get("SUPABASE_KEY") or source.get("SUPABASE_ANON_KEY") or "").strip()
