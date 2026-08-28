from fastapi.testclient import TestClient
import pytest

from api.main import app
from api.services.demo_data import DEMO_PROFILE_ID, reset_demo_data
from api.services.supabase_client import get_supabase_client


@pytest.fixture(autouse=True)
def restore_demo_state():
    reset_demo_data()
    yield
    reset_demo_data()


def local_demo_client(monkeypatch) -> TestClient:
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    get_supabase_client.cache_clear()
    reset_demo_data()
    return TestClient(app)


def test_local_demo_endpoints_work_without_supabase_credentials(monkeypatch) -> None:
    client = local_demo_client(monkeypatch)

    response = client.get(f"/profiles/{DEMO_PROFILE_ID}/transactions")

    assert response.status_code == 200
    assert len(response.json()) == 36


def test_local_demo_operation_updates_dashboard_and_reset_restores_it(monkeypatch) -> None:
    client = local_demo_client(monkeypatch)

    create_response = client.post(
        f"/profiles/{DEMO_PROFILE_ID}/transactions",
        json={
            "transaction_type": "expense",
            "description": "Despesa de teste",
            "amount": "100.00",
            "category": "Outros",
            "transaction_date": "2026-08-26",
        },
    )
    dashboard_response = client.get("/demo/dashboard")

    assert create_response.status_code == 201
    assert dashboard_response.json()["metrics"]["monthly_expenses"] == "2769.90"

    reset_response = client.post("/demo/reset")

    assert reset_response.status_code == 200
    assert reset_response.json()["metrics"]["monthly_expenses"] == "2669.90"


def test_local_demo_supports_debts_and_planning_operations(monkeypatch) -> None:
    client = local_demo_client(monkeypatch)

    debt_response = client.post(
        f"/profiles/{DEMO_PROFILE_ID}/debts",
        json={
            "name": "Divida de teste",
            "current_amount": "800.00",
            "monthly_payment": "80.00",
            "due_day": 9,
        },
    )
    debt_id = debt_response.json()["id"]
    update_debt_response = client.patch(
        f"/debts/{debt_id}",
        json={"current_amount": "640.00", "status": "paused"},
    )
    savings_response = client.put(
        f"/profiles/{DEMO_PROFILE_ID}/savings-goal",
        json={
            "name": "Reserva ajustada",
            "target_amount": "2000.00",
            "current_amount": "600.00",
            "monthly_saving": "300.00",
        },
    )
    purchase_response = client.put(
        f"/profiles/{DEMO_PROFILE_ID}/purchase-goal",
        json={
            "name": "Curso profissional",
            "target_amount": "1800.00",
            "monthly_saving": "200.00",
        },
    )

    assert debt_response.status_code == 201
    assert update_debt_response.status_code == 200
    assert update_debt_response.json()["status"] == "paused"
    assert savings_response.status_code == 200
    assert savings_response.json()["name"] == "Reserva ajustada"
    assert purchase_response.status_code == 200
    assert purchase_response.json()["name"] == "Curso profissional"


def test_demo_reset_does_not_run_when_supabase_is_configured(monkeypatch) -> None:
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "example-key")
    get_supabase_client.cache_clear()
    client = TestClient(app)

    response = client.post("/demo/reset")

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Demo reset is only available in local demo mode.",
    }
