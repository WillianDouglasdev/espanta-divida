from copy import deepcopy
from decimal import Decimal
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.services.csv_export_service import transactions_to_csv
from api.services.data_service import get_finance_data_service
from api.services.errors import ResourceNotFoundError


PROFILE_ID = UUID("11111111-1111-4111-8111-111111111111")
MISSING_ID = UUID("99999999-9999-4999-8999-999999999999")
TRANSACTION_ID = UUID("22222222-2222-4222-8222-222222222222")
DEBT_ID = UUID("33333333-3333-4333-8333-333333333333")
SAVINGS_GOAL_ID = UUID("44444444-4444-4444-8444-444444444444")
PURCHASE_GOAL_ID = UUID("55555555-5555-4555-8555-555555555555")


class FakeFinanceDataService:
    def __init__(self) -> None:
        self.profiles: dict[str, dict] = {}
        self.transactions: dict[str, dict] = {}
        self.debts: dict[str, dict] = {}
        self.savings_goal: dict | None = None
        self.purchase_goal: dict | None = None

    def get_profile(self, profile_id: UUID) -> dict:
        profile = self.profiles.get(str(profile_id))
        if not profile:
            raise ResourceNotFoundError("profile not found")
        return deepcopy(profile)

    def upsert_profile(self, profile_id: UUID, profile) -> dict:
        data = profile.model_dump(mode="json")
        data["id"] = str(profile_id)
        self.profiles[str(profile_id)] = data
        return deepcopy(data)

    def list_transactions(self, profile_id: UUID) -> list[dict]:
        return [
            deepcopy(transaction)
            for transaction in self.transactions.values()
            if transaction["profile_id"] == str(profile_id)
        ]

    def create_transaction(self, profile_id: UUID, transaction) -> list[dict]:
        data = transaction.model_dump(mode="json")
        data["id"] = str(TRANSACTION_ID)
        data["profile_id"] = str(profile_id)
        data["recurrence_group_id"] = None
        self.transactions[str(TRANSACTION_ID)] = data
        return [deepcopy(data)]

    def update_transaction(self, transaction_id: UUID, transaction) -> dict:
        data = self.transactions.get(str(transaction_id))
        if not data:
            raise ResourceNotFoundError("transaction not found")
        data.update(transaction.model_dump(mode="json", exclude_unset=True))
        return deepcopy(data)

    def delete_transaction(self, transaction_id: UUID) -> None:
        if str(transaction_id) not in self.transactions:
            raise ResourceNotFoundError("transaction not found")
        del self.transactions[str(transaction_id)]

    def list_debts(self, profile_id: UUID) -> list[dict]:
        return [
            deepcopy(debt)
            for debt in self.debts.values()
            if debt["profile_id"] == str(profile_id)
        ]

    def create_debt(self, profile_id: UUID, debt) -> dict:
        data = debt.model_dump(mode="json")
        data["id"] = str(DEBT_ID)
        data["profile_id"] = str(profile_id)
        self.debts[str(DEBT_ID)] = data
        return deepcopy(data)

    def update_debt(self, debt_id: UUID, debt) -> dict:
        data = self.debts.get(str(debt_id))
        if not data:
            raise ResourceNotFoundError("debt not found")
        data.update(debt.model_dump(mode="json", exclude_unset=True))
        return deepcopy(data)

    def delete_debt(self, debt_id: UUID) -> None:
        if str(debt_id) not in self.debts:
            raise ResourceNotFoundError("debt not found")
        del self.debts[str(debt_id)]

    def get_current_savings_goal(self, profile_id: UUID) -> dict:
        if not self.savings_goal or self.savings_goal["profile_id"] != str(profile_id):
            raise ResourceNotFoundError("savings goal not found")
        return deepcopy(self.savings_goal)

    def upsert_savings_goal(self, profile_id: UUID, goal) -> dict:
        data = goal.model_dump(mode="json")
        data["id"] = str(SAVINGS_GOAL_ID)
        data["profile_id"] = str(profile_id)
        self.savings_goal = data
        return deepcopy(data)

    def delete_current_savings_goal(self, profile_id: UUID) -> None:
        self.get_current_savings_goal(profile_id)
        self.savings_goal = None

    def get_planned_purchase_goal(self, profile_id: UUID) -> dict:
        if not self.purchase_goal or self.purchase_goal["profile_id"] != str(profile_id):
            raise ResourceNotFoundError("purchase goal not found")
        return deepcopy(self.purchase_goal)

    def upsert_purchase_goal(self, profile_id: UUID, goal) -> dict:
        data = goal.model_dump(mode="json")
        data["id"] = str(PURCHASE_GOAL_ID)
        data["profile_id"] = str(profile_id)
        self.purchase_goal = data
        return deepcopy(data)

    def delete_planned_purchase_goal(self, profile_id: UUID) -> None:
        self.get_planned_purchase_goal(profile_id)
        self.purchase_goal = None


@pytest.fixture
def fake_service() -> FakeFinanceDataService:
    service = FakeFinanceDataService()
    app.dependency_overrides[get_finance_data_service] = lambda: service
    yield service
    app.dependency_overrides.clear()


@pytest.fixture
def client(fake_service: FakeFinanceDataService) -> TestClient:
    return TestClient(app)


def test_profile_can_be_created_or_updated_and_fetched(client: TestClient) -> None:
    response = client.put(
        f"/profiles/{PROFILE_ID}",
        json={
            "display_name": "Perfil teste",
            "monthly_income": "4200.00",
            "notes": "Demo",
        },
    )

    assert response.status_code == 200
    assert response.json()["monthly_income"] == "4200.00"

    get_response = client.get(f"/profiles/{PROFILE_ID}")

    assert get_response.status_code == 200
    assert get_response.json()["display_name"] == "Perfil teste"


def test_write_endpoint_remains_available_in_development(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("APP_ENV", "development")

    response = client.post(
        f"/profiles/{PROFILE_ID}/transactions",
        json={
            "transaction_type": "expense",
            "description": "Mercado",
            "amount": "120.50",
            "category": "Alimentacao",
            "transaction_date": "2026-08-10",
        },
    )

    assert response.status_code == 201


@pytest.mark.parametrize(
    ("method", "path", "json_body"),
    [
        (
            "put",
            f"/profiles/{PROFILE_ID}",
            {"display_name": "Perfil", "monthly_income": "4200.00"},
        ),
        (
            "post",
            f"/profiles/{PROFILE_ID}/transactions",
            {
                "transaction_type": "expense",
                "description": "Mercado",
                "amount": "120.50",
                "category": "Alimentacao",
                "transaction_date": "2026-08-10",
            },
        ),
        (
            "patch",
            f"/transactions/{TRANSACTION_ID}",
            {"amount": "130.00"},
        ),
        ("delete", f"/transactions/{TRANSACTION_ID}", None),
        (
            "post",
            f"/profiles/{PROFILE_ID}/debts",
            {
                "name": "Cartao",
                "current_amount": "1500.00",
                "monthly_payment": "250.00",
                "due_day": 12,
            },
        ),
        (
            "patch",
            f"/debts/{DEBT_ID}",
            {"current_amount": "1200.00"},
        ),
        ("delete", f"/debts/{DEBT_ID}", None),
        (
            "put",
            f"/profiles/{PROFILE_ID}/savings-goal",
            {
                "name": "Reserva",
                "target_amount": "1500.00",
                "current_amount": "300.00",
                "monthly_saving": "200.00",
            },
        ),
        ("delete", f"/profiles/{PROFILE_ID}/savings-goal", None),
        (
            "put",
            f"/profiles/{PROFILE_ID}/purchase-goal",
            {
                "name": "Notebook",
                "target_amount": "3200.00",
                "monthly_saving": "300.00",
            },
        ),
        ("delete", f"/profiles/{PROFILE_ID}/purchase-goal", None),
        ("post", "/demo/reset", None),
    ],
)
def test_write_endpoints_are_blocked_in_production(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    method: str,
    path: str,
    json_body: dict | None,
    ) -> None:
    monkeypatch.setenv("APP_ENV", "production")

    if json_body is None:
        response = getattr(client, method)(path)
    else:
        response = getattr(client, method)(path, json=json_body)

    assert response.status_code == 403
    assert response.json() == {
        "detail": "A demonstração pública é somente leitura.",
    }


def test_read_endpoints_remain_available_in_production(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("APP_ENV", "production")

    list_response = client.get(f"/profiles/{PROFILE_ID}/transactions")
    csv_response = client.get(f"/profiles/{PROFILE_ID}/transactions.csv")
    mode_response = client.get("/demo/mode")

    assert list_response.status_code == 200
    assert csv_response.status_code == 200
    assert mode_response.status_code == 200
    assert mode_response.json() == {
        "read_only": True,
        "message": "A demonstração pública é somente leitura.",
    }


def test_transaction_can_be_created_listed_and_deleted(client: TestClient) -> None:
    create_response = client.post(
        f"/profiles/{PROFILE_ID}/transactions",
        json={
            "transaction_type": "expense",
            "description": "Mercado",
            "amount": "120.50",
            "category": "Alimentacao",
            "transaction_date": "2026-08-10",
        },
    )

    assert create_response.status_code == 201
    assert create_response.json()["transactions"][0]["amount"] == "120.50"

    list_response = client.get(f"/profiles/{PROFILE_ID}/transactions")

    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    delete_response = client.delete(f"/transactions/{TRANSACTION_ID}")

    assert delete_response.status_code == 204
    assert client.get(f"/profiles/{PROFILE_ID}/transactions").json() == []


def test_transactions_can_be_exported_as_csv(client: TestClient) -> None:
    client.post(
        f"/profiles/{PROFILE_ID}/transactions",
        json={
            "transaction_type": "expense",
            "description": "Mercado",
            "amount": "120.50",
            "category": "Alimentacao",
            "transaction_date": "2026-08-10",
        },
    )

    response = client.get(f"/profiles/{PROFILE_ID}/transactions.csv")

    assert response.status_code == 200
    assert response.headers["content-type"] == "text/csv; charset=utf-8"
    assert response.headers["content-disposition"] == (
        'attachment; filename="espanta-divida-movimentacoes.csv"'
    )
    assert response.text.splitlines() == [
        "data,tipo,descricao,categoria,valor",
        "2026-08-10,Despesa,Mercado,Alimentacao,120.50",
    ]


def test_transactions_csv_service_writes_clear_headers_and_money() -> None:
    csv_data = transactions_to_csv(
        [
            {
                "transaction_type": "income",
                "description": "Salario",
                "amount": Decimal("4200"),
                "category": None,
                "transaction_date": "2026-08-05",
            }
        ]
    )

    assert csv_data == (
        "data,tipo,descricao,categoria,valor\n"
        "2026-08-05,Receita,Salario,,4200.00\n"
    )


def test_debt_can_be_created_and_updated(client: TestClient) -> None:
    create_response = client.post(
        f"/profiles/{PROFILE_ID}/debts",
        json={
            "name": "Cartao",
            "current_amount": "1500.00",
            "monthly_payment": "250.00",
            "due_day": 12,
        },
    )

    assert create_response.status_code == 201

    update_response = client.patch(
        f"/debts/{DEBT_ID}",
        json={"current_amount": "1200.00", "status": "active"},
    )

    assert update_response.status_code == 200
    assert update_response.json()["current_amount"] == "1200.00"


def test_savings_goal_can_be_created_updated_fetched_and_removed(client: TestClient) -> None:
    create_response = client.put(
        f"/profiles/{PROFILE_ID}/savings-goal",
        json={
            "name": "Reserva",
            "target_amount": "1500.00",
            "current_amount": "300.00",
            "monthly_saving": "200.00",
        },
    )

    assert create_response.status_code == 200

    update_response = client.put(
        f"/profiles/{PROFILE_ID}/savings-goal",
        json={
            "name": "Reserva inicial",
            "target_amount": "1500.00",
            "current_amount": "500.00",
            "monthly_saving": "250.00",
        },
    )

    assert update_response.status_code == 200
    assert update_response.json()["current_amount"] == "500.00"
    assert client.get(f"/profiles/{PROFILE_ID}/savings-goal").status_code == 200
    assert client.delete(f"/profiles/{PROFILE_ID}/savings-goal").status_code == 204


def test_purchase_goal_can_be_created_updated_fetched_and_removed(client: TestClient) -> None:
    create_response = client.put(
        f"/profiles/{PROFILE_ID}/purchase-goal",
        json={
            "name": "Notebook",
            "target_amount": "3200.00",
            "monthly_saving": "300.00",
        },
    )

    assert create_response.status_code == 200

    update_response = client.put(
        f"/profiles/{PROFILE_ID}/purchase-goal",
        json={
            "name": "Notebook para estudos",
            "target_amount": "3200.00",
            "monthly_saving": "350.00",
        },
    )

    assert update_response.status_code == 200
    assert update_response.json()["monthly_saving"] == "350.00"
    assert client.get(f"/profiles/{PROFILE_ID}/purchase-goal").status_code == 200
    assert client.delete(f"/profiles/{PROFILE_ID}/purchase-goal").status_code == 204


def test_invalid_transaction_payload_returns_422(client: TestClient) -> None:
    response = client.post(
        f"/profiles/{PROFILE_ID}/transactions",
        json={
            "transaction_type": "expense",
            "description": "Sem categoria",
            "amount": "-10.00",
            "transaction_date": "2026-08-10",
        },
    )

    assert response.status_code == 422


def test_missing_resource_returns_404(client: TestClient) -> None:
    response = client.get(f"/profiles/{MISSING_ID}/savings-goal")

    assert response.status_code == 404
    assert response.json() == {"detail": "Resource not found."}
