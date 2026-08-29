from datetime import date
from decimal import Decimal
from typing import Any
from uuid import UUID

from api.schemas.transactions import TransactionCreate
from api.schemas.debts import DebtCreate, DebtUpdate
from api.schemas.profiles import ProfileUpsert
from api.services import dashboard_service
from api.services.data_service import FinanceDataService
from api.services.demo_data import DEMO_PROFILE_ID


class FakeResponse:
    def __init__(self, data: Any) -> None:
        self.data = data


class FakeSupabaseQuery:
    def __init__(self, client: "FakeSupabaseClient", table_name: str) -> None:
        self.client = client
        self.table_name = table_name
        self.filters: list[tuple[str, Any]] = []
        self.operation: str | None = None
        self.payload: Any = None
        self.single_result = False
        self.maybe_single_result = False

    def select(self, columns: str) -> "FakeSupabaseQuery":
        return self

    def eq(self, column: str, value: Any) -> "FakeSupabaseQuery":
        self.filters.append((column, value))
        return self

    def order(self, column: str) -> "FakeSupabaseQuery":
        return self

    def single(self) -> "FakeSupabaseQuery":
        self.single_result = True
        return self

    def maybe_single(self) -> "FakeSupabaseQuery":
        self.maybe_single_result = True
        return self

    def insert(self, payload: Any) -> "FakeSupabaseQuery":
        self.operation = "insert"
        self.payload = payload
        return self

    def update(self, payload: Any) -> "FakeSupabaseQuery":
        self.operation = "update"
        self.payload = payload
        return self

    def upsert(self, payload: Any) -> "FakeSupabaseQuery":
        self.operation = "upsert"
        self.payload = payload
        return self

    def execute(self) -> FakeResponse:
        if self.operation:
            return FakeResponse(self.client.operation_results[(self.table_name, self.operation)])

        records = self.client.data_by_table.get(self.table_name, [])
        if isinstance(records, dict):
            records = [records]

        for column, value in self.filters:
            records = [record for record in records if record.get(column) == value]

        if self.single_result or self.maybe_single_result:
            return FakeResponse(records[0] if records else None)
        return FakeResponse(records)


class FakeSupabaseClient:
    def __init__(
        self,
        data_by_table: dict[str, Any] | None = None,
        operation_results: dict[tuple[str, str], Any] | None = None,
    ) -> None:
        self.data_by_table = data_by_table or {}
        self.operation_results = operation_results or {}

    def table(self, table_name: str) -> FakeSupabaseQuery:
        return FakeSupabaseQuery(self, table_name)


def test_recurring_expense_is_materialized_as_limited_monthly_transactions() -> None:
    service = FinanceDataService(client=None)
    transaction = TransactionCreate(
        transaction_type="expense",
        description="Assinatura",
        amount=Decimal("39.90"),
        category="Assinaturas",
        transaction_date=date(2026, 1, 31),
        recurrence_months=3,
    )

    payloads = service._transaction_payloads(
        UUID("11111111-1111-4111-8111-111111111111"),
        transaction,
    )

    assert len(payloads) == 3
    assert [payload["transaction_date"] for payload in payloads] == [
        "2026-01-31",
        "2026-02-28",
        "2026-03-31",
    ]
    assert len({payload["recurrence_group_id"] for payload in payloads}) == 1
    assert all(payload["recurrence_months"] == 3 for payload in payloads)


def test_supabase_money_fields_are_normalized_to_decimal_only_where_expected() -> None:
    profile = FinanceDataService._normalize_supabase_record(
        "profiles",
        {
            "id": "profile-id",
            "display_name": "Perfil",
            "monthly_income": 4200.0,
        },
    )
    transaction = FinanceDataService._normalize_supabase_record(
        "transactions",
        {
            "id": "transaction-id",
            "profile_id": "profile-id",
            "transaction_type": "expense",
            "amount": 4500.0,
            "transaction_date": "2026-08-10",
            "recurrence_months": 3,
            "category": "Moradia",
        },
    )
    debt = FinanceDataService._normalize_supabase_record(
        "debts",
        {
            "id": "debt-id",
            "current_amount": 1000.0,
            "monthly_payment": 200,
            "due_day": 12,
            "status": "active",
        },
    )
    savings_goal = FinanceDataService._normalize_supabase_record(
        "savings_goals",
        {
            "id": "savings-id",
            "target_amount": 1500.0,
            "current_amount": 500.0,
            "monthly_saving": 250.0,
            "status": "active",
        },
    )
    purchase_goal = FinanceDataService._normalize_supabase_record(
        "purchase_goals",
        {
            "id": "purchase-id",
            "target_amount": 3200.0,
            "monthly_saving": 300.0,
            "status": "planned",
        },
    )

    assert profile["monthly_income"] == Decimal("4200.0")
    assert transaction["amount"] == Decimal("4500.0")
    assert isinstance(transaction["amount"], Decimal)
    assert transaction["id"] == "transaction-id"
    assert transaction["transaction_date"] == "2026-08-10"
    assert transaction["recurrence_months"] == 3
    assert debt["current_amount"] == Decimal("1000.0")
    assert debt["monthly_payment"] == Decimal("200")
    assert debt["due_day"] == 12
    assert savings_goal["target_amount"] == Decimal("1500.0")
    assert savings_goal["current_amount"] == Decimal("500.0")
    assert savings_goal["monthly_saving"] == Decimal("250.0")
    assert purchase_goal["target_amount"] == Decimal("3200.0")
    assert purchase_goal["monthly_saving"] == Decimal("300.0")


def test_supabase_float_money_is_normalized_before_dashboard_analytics(monkeypatch) -> None:
    profile_id = str(DEMO_PROFILE_ID)
    service = FinanceDataService(
        FakeSupabaseClient(
            {
                "profiles": {
                    "id": profile_id,
                    "display_name": "Perfil Supabase",
                    "monthly_income": 4500.0,
                },
                "transactions": [
                    {
                        "id": "transaction-income",
                        "profile_id": profile_id,
                        "transaction_type": "income",
                        "description": "Salario",
                        "amount": 4500.0,
                        "transaction_date": "2026-08-05",
                        "category": None,
                    },
                    {
                        "id": "transaction-expense",
                        "profile_id": profile_id,
                        "transaction_type": "expense",
                        "description": "Aluguel",
                        "amount": 1200.0,
                        "transaction_date": "2026-08-06",
                        "category": "Moradia",
                    },
                ],
                "debts": [
                    {
                        "id": "debt-id",
                        "profile_id": profile_id,
                        "name": "Cartao",
                        "current_amount": 900.0,
                        "monthly_payment": 150.0,
                        "due_day": 10,
                        "status": "active",
                    }
                ],
                "savings_goals": {
                    "id": "savings-id",
                    "profile_id": profile_id,
                    "name": "Reserva",
                    "target_amount": 1000.0,
                    "current_amount": 250.0,
                    "monthly_saving": 100.0,
                    "status": "active",
                },
                "purchase_goals": {
                    "id": "purchase-id",
                    "profile_id": profile_id,
                    "name": "Notebook",
                    "target_amount": 3200.0,
                    "monthly_saving": 300.0,
                    "status": "planned",
                },
            }
        )
    )

    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "example-key")
    monkeypatch.setattr(dashboard_service, "get_finance_data_service", lambda: service)

    dashboard = dashboard_service.get_demo_dashboard()

    assert dashboard.metrics.monthly_income == Decimal("4500.00")
    assert dashboard.metrics.monthly_expenses == Decimal("1200.00")
    assert dashboard.metrics.monthly_debt_payments == Decimal("150.00")
    assert dashboard.metrics.total_active_debt == Decimal("900.00")
    assert dashboard.savings_goal_projection.target_amount == Decimal("1000.00")
    assert dashboard.purchase_projection.target_amount == Decimal("3200.00")


def test_supabase_create_update_and_read_results_are_normalized() -> None:
    service = FinanceDataService(
        FakeSupabaseClient(
            data_by_table={
                "profiles": {
                    "id": str(DEMO_PROFILE_ID),
                    "display_name": "Perfil",
                    "monthly_income": 4200.0,
                }
            },
            operation_results={
                (
                    "profiles",
                    "upsert",
                ): {
                    "id": str(DEMO_PROFILE_ID),
                    "display_name": "Perfil",
                    "monthly_income": 4300.0,
                },
                (
                    "debts",
                    "insert",
                ): {
                    "id": "30000000-0000-4000-8000-000000000001",
                    "profile_id": str(DEMO_PROFILE_ID),
                    "name": "Cartao",
                    "current_amount": 1500.0,
                    "monthly_payment": 250.0,
                    "due_day": 12,
                    "status": "active",
                },
                (
                    "debts",
                    "update",
                ): {
                    "id": "30000000-0000-4000-8000-000000000001",
                    "profile_id": str(DEMO_PROFILE_ID),
                    "name": "Cartao",
                    "current_amount": 1200.0,
                    "monthly_payment": 200.0,
                    "due_day": 12,
                    "status": "active",
                },
            },
        )
    )

    profile = service.get_profile(DEMO_PROFILE_ID)
    upserted_profile = service.upsert_profile(
        DEMO_PROFILE_ID,
        ProfileUpsert(display_name="Perfil", monthly_income=Decimal("4300.00")),
    )
    created_debt = service.create_debt(
        DEMO_PROFILE_ID,
        DebtCreate(
            name="Cartao",
            current_amount=Decimal("1500.00"),
            monthly_payment=Decimal("250.00"),
            due_day=12,
        ),
    )
    updated_debt = service.update_debt(
        UUID("30000000-0000-4000-8000-000000000001"),
        DebtUpdate(current_amount=Decimal("1200.00"), monthly_payment=Decimal("200.00")),
    )

    assert profile["monthly_income"] == Decimal("4200.0")
    assert upserted_profile["monthly_income"] == Decimal("4300.0")
    assert created_debt["current_amount"] == Decimal("1500.0")
    assert created_debt["monthly_payment"] == Decimal("250.0")
    assert updated_debt["current_amount"] == Decimal("1200.0")
    assert updated_debt["monthly_payment"] == Decimal("200.0")
