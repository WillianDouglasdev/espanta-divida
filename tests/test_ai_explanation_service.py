import httpx

from api.schemas.explanation import ExplanationSource
from api.services.ai_explanation_service import (
    AIExplanationSettings,
    build_explanation_context,
    explain_dashboard,
    get_ai_explanation_settings,
)
from api.services.dashboard_service import get_demo_dashboard
from api.services.demo_data import reset_demo_data
from api.services.supabase_client import get_supabase_client


def dashboard_fixture(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    get_supabase_client.cache_clear()
    reset_demo_data()
    return get_demo_dashboard()


def enabled_settings() -> AIExplanationSettings:
    return AIExplanationSettings(
        enabled=True,
        api_key="test-key",
        base_url="https://ai.example.test/v1",
        model="demo-model",
    )


def test_ai_explanation_disabled_returns_deterministic_fallback(monkeypatch) -> None:
    dashboard = dashboard_fixture(monkeypatch)

    result = explain_dashboard(
        dashboard,
        settings=AIExplanationSettings(
            enabled=False,
            api_key="test-key",
            base_url="https://ai.example.test/v1",
            model="demo-model",
        ),
    )

    assert result.source == ExplanationSource.DETERMINISTIC
    assert "Margem mensal pequena" in result.explanation


def test_ai_explanation_missing_key_returns_deterministic_fallback(monkeypatch) -> None:
    dashboard = dashboard_fixture(monkeypatch)

    result = explain_dashboard(
        dashboard,
        settings=AIExplanationSettings(
            enabled=True,
            api_key="",
            base_url="https://ai.example.test/v1",
            model="demo-model",
        ),
    )

    assert result.source == ExplanationSource.DETERMINISTIC


def test_ai_explanation_uses_provider_response_when_valid(monkeypatch) -> None:
    dashboard = dashboard_fixture(monkeypatch)

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url == "https://ai.example.test/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer test-key"
        payload = request.read().decode("utf-8")
        assert "STABILIZATION" in payload
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"content": "Explicacao curta baseada nos dados."}}
                ]
            },
        )

    result = explain_dashboard(
        dashboard,
        settings=enabled_settings(),
        transport=httpx.MockTransport(handler),
    )

    assert result.source == ExplanationSource.AI
    assert result.explanation == "Explicacao curta baseada nos dados."


def test_ai_explanation_provider_error_returns_fallback(monkeypatch) -> None:
    dashboard = dashboard_fixture(monkeypatch)

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"error": "provider unavailable"})

    result = explain_dashboard(
        dashboard,
        settings=enabled_settings(),
        transport=httpx.MockTransport(handler),
    )

    assert result.source == ExplanationSource.DETERMINISTIC


def test_ai_explanation_invalid_response_returns_fallback(monkeypatch) -> None:
    dashboard = dashboard_fixture(monkeypatch)

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"choices": []})

    result = explain_dashboard(
        dashboard,
        settings=enabled_settings(),
        transport=httpx.MockTransport(handler),
    )

    assert result.source == ExplanationSource.DETERMINISTIC


def test_explanation_context_does_not_include_raw_records(monkeypatch) -> None:
    dashboard = dashboard_fixture(monkeypatch)

    context = build_explanation_context(dashboard)

    assert "transactions" not in context
    assert "debts" not in context
    assert context["diagnosis"]["stage"] == "STABILIZATION"
    assert context["metrics"]["available_margin"] == "330.10"


def test_ai_settings_read_generic_environment(monkeypatch) -> None:
    monkeypatch.setenv("AI_ENABLED", "true")
    monkeypatch.setenv("AI_API_KEY", "secret")
    monkeypatch.setenv("AI_BASE_URL", "https://ai.example.test/v1")
    monkeypatch.setenv("AI_MODEL", "demo-model")

    settings = get_ai_explanation_settings()

    assert settings.enabled is True
    assert settings.api_key == "secret"
    assert settings.base_url == "https://ai.example.test/v1"
    assert settings.model == "demo-model"
