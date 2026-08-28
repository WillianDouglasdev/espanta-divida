from datetime import date
from decimal import Decimal
from uuid import UUID

from api.schemas.transactions import TransactionCreate
from api.services.data_service import FinanceDataService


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
