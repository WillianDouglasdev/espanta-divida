from fastapi.testclient import TestClient

from api.main import app, get_allowed_origins
from api.services.supabase_client import get_supabase_client


client = TestClient(app)


def test_health_check_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_serves_landing_page() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "EspantaD&iacute;vida" in response.text


def test_app_route_serves_demo_page() -> None:
    response = client.get("/app")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "dashboard-view" in response.text


def test_frontend_static_assets_are_served_by_fastapi() -> None:
    css_response = client.get("/css/styles.css")
    js_response = client.get("/js/app.js")

    assert css_response.status_code == 200
    assert "text/css" in css_response.headers["content-type"]
    assert js_response.status_code == 200
    assert "javascript" in js_response.headers["content-type"]


def test_database_health_check_reports_configuration_state() -> None:
    response = client.get("/health/database")

    assert response.status_code == 200
    assert "configured" in response.json()


def test_cors_allows_local_live_server_origin() -> None:
    response = client.options(
        "/demo/dashboard",
        headers={
            "Origin": "http://127.0.0.1:5500",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5500"


def test_allowed_origins_can_be_configured_by_environment(monkeypatch) -> None:
    monkeypatch.setenv("API_ALLOWED_ORIGINS", "https://demo.example.com, http://localhost:5500")

    assert get_allowed_origins() == [
        "https://demo.example.com",
        "http://localhost:5500",
    ]


def test_profile_endpoint_without_supabase_config_uses_local_demo(monkeypatch) -> None:
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    get_supabase_client.cache_clear()

    response = client.get("/profiles/11111111-1111-4111-8111-111111111111")

    assert response.status_code == 200
    assert response.json()["display_name"] == "Perfil demonstrativo"


def test_public_demo_read_endpoints_remain_available_in_production(monkeypatch) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    get_supabase_client.cache_clear()

    dashboard_response = client.get("/demo/dashboard")
    explanation_response = client.post("/demo/explanation")
    health_response = client.get("/health")

    assert dashboard_response.status_code == 200
    assert explanation_response.status_code == 200
    assert health_response.status_code == 200
