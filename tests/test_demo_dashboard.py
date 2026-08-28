from decimal import Decimal

from fastapi.testclient import TestClient

from api.main import app
from api.services import dashboard_service
from api.services.dashboard_service import build_dashboard
from api.services.supabase_client import get_supabase_client


def test_demo_dashboard_endpoint_returns_calculated_snapshot(monkeypatch) -> None:
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    get_supabase_client.cache_clear()
    client = TestClient(app)

    response = client.get("/demo/dashboard")

    assert response.status_code == 200
    data = response.json()
    assert data["profile_id"] == str(dashboard_service.DEMO_PROFILE_ID)
    assert data["period"] == "2026-08"
    assert data["metrics"]["monthly_income"] == "4200.00"
    assert data["metrics"]["monthly_expenses"] == "2669.90"
    assert data["metrics"]["monthly_debt_payments"] == "1200.00"
    assert data["metrics"]["total_active_debt"] == "9300.00"
    assert data["metrics"]["available_margin"] == "330.10"
    assert data["diagnosis"]["stage"] == "STABILIZATION"
    assert len(data["insights"]) > 0
    assert len(data["insights"]) <= 4
    assert data["purchase_projection"]["name"] == "Notebook para estudos"
    assert data["purchase_projection"]["initial_target_amount"] == "1280.00"
    assert data["purchase_projection"]["months_to_initial_target"] == 5
    assert data["purchase_projection"]["months_to_full_target"] == 11
    assert data["purchase_projection"]["status"] == "CAUTION"
    assert len(data["debt_projections"]) == 3
    assert data["savings_goal_projection"]["remaining_amount"] == "1000.00"
    assert data["savings_goal_projection"]["estimated_months"] == 4
    assert data["primary_risk"] == "Margem mensal pequena"
    assert data["featured_projection"] == "Reserva inicial em aproximadamente 4 meses"
    assert len(data["diagnosis_reasons"]) == 4
    assert data["diagnosis_reasons"][0]["title"] == "Saldo mensal positivo"
    assert [item["month"] for item in data["monthly_history"]] == [
        "2026-03",
        "2026-04",
        "2026-05",
        "2026-06",
        "2026-07",
        "2026-08",
    ]
    assert data["monthly_history"][0]["label"] == "Mar"
    assert data["monthly_history"][-1]["margin"] == "330.10"
    assert data["current_month_categories"][0] == {
        "category": "Moradia",
        "amount": "1450.00",
        "percentage": "54.31",
    }
    assert len(data["debts"]) == 3


def test_demo_explanation_endpoint_returns_fallback_without_ai(monkeypatch) -> None:
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    monkeypatch.setenv("AI_ENABLED", "false")
    get_supabase_client.cache_clear()
    client = TestClient(app)

    response = client.post("/demo/explanation")

    assert response.status_code == 200
    data = response.json()
    assert data["source"] == "DETERMINISTIC"
    assert "Margem mensal pequena" in data["explanation"]


def test_dashboard_builder_uses_latest_transaction_month_only() -> None:
    dashboard = build_dashboard(
        profile={
            "id": str(dashboard_service.DEMO_PROFILE_ID),
            "display_name": "Perfil",
        },
        transactions=[
            {"transaction_type": "income", "amount": Decimal("1000.00"), "transaction_date": "2026-07-05"},
            {"transaction_type": "expense", "amount": Decimal("900.00"), "transaction_date": "2026-07-06"},
            {"transaction_type": "income", "amount": Decimal("2000.00"), "transaction_date": "2026-08-05"},
            {"transaction_type": "expense", "amount": Decimal("500.00"), "transaction_date": "2026-08-06"},
        ],
        debts=[],
    )

    assert dashboard.period == "2026-08"
    assert dashboard.metrics.monthly_income == Decimal("2000.00")
    assert dashboard.metrics.monthly_expenses == Decimal("500.00")
    assert [point.month for point in dashboard.monthly_history] == ["2026-07", "2026-08"]
    assert dashboard.current_month_categories[0].amount == Decimal("500.00")


def test_dashboard_builder_returns_only_active_debts() -> None:
    dashboard = build_dashboard(
        profile={
            "id": str(dashboard_service.DEMO_PROFILE_ID),
            "display_name": "Perfil",
        },
        transactions=[
            {"transaction_type": "income", "amount": Decimal("2000.00"), "transaction_date": "2026-08-05"},
        ],
        debts=[
            {
                "name": "Ativa",
                "current_amount": Decimal("1000.00"),
                "monthly_payment": Decimal("100.00"),
                "status": "active",
            },
            {
                "name": "Paga",
                "current_amount": Decimal("500.00"),
                "monthly_payment": Decimal("50.00"),
                "status": "paid",
            },
        ],
    )

    assert [debt.name for debt in dashboard.debts] == ["Ativa"]
    assert dashboard.metrics.total_active_debt == Decimal("1000.00")
