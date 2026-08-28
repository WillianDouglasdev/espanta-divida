import pytest

from api.services import supabase_client
from api.services.supabase_client import SupabaseConfigError, get_supabase_settings


def test_supabase_settings_require_url_and_key() -> None:
    with pytest.raises(SupabaseConfigError):
        get_supabase_settings({})


def test_supabase_settings_reads_environment_values() -> None:
    settings = get_supabase_settings(
        {
            "SUPABASE_URL": "https://example.supabase.co",
            "SUPABASE_KEY": "anon-key",
        }
    )

    assert settings.url == "https://example.supabase.co"
    assert settings.key == "anon-key"


def test_supabase_client_initialization_uses_configured_values(monkeypatch: pytest.MonkeyPatch) -> None:
    created_with = {}
    expected_client = object()

    def fake_create_client(url: str, anon_key: str) -> object:
        created_with["url"] = url
        created_with["anon_key"] = anon_key
        return expected_client

    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "anon-key")
    monkeypatch.setattr(supabase_client, "create_client", fake_create_client)
    supabase_client.get_supabase_client.cache_clear()

    client = supabase_client.get_supabase_client()

    assert client is expected_client
    assert created_with == {
        "url": "https://example.supabase.co",
        "anon_key": "anon-key",
    }

    supabase_client.get_supabase_client.cache_clear()


def test_supabase_settings_accepts_legacy_anon_key_name() -> None:
    settings = get_supabase_settings(
        {
            "SUPABASE_URL": "https://example.supabase.co",
            "SUPABASE_ANON_KEY": "legacy-key",
        }
    )

    assert settings.key == "legacy-key"
