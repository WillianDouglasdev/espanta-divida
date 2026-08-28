from decimal import Decimal

import pytest

from api.analytics.financial_history import (
    build_current_month_categories,
    build_monthly_history,
)


def transaction(
    transaction_type: str,
    amount: str | float,
    transaction_date: str,
    category: str | None = None,
) -> dict:
    item = {
        "transaction_type": transaction_type,
        "amount": Decimal(amount) if isinstance(amount, str) else amount,
        "transaction_date": transaction_date,
    }
    if category:
        item["category"] = category
    return item


def debt(current_amount: str, monthly_payment: str, status: str = "active") -> dict:
    return {
        "current_amount": Decimal(current_amount),
        "monthly_payment": Decimal(monthly_payment),
        "status": status,
    }


def test_monthly_history_is_chronological_and_aggregated() -> None:
    history = build_monthly_history(
        transactions=[
            transaction("expense", "300.00", "2026-03-08"),
            transaction("income", "1000.00", "2026-01-05"),
            transaction("expense", "200.00", "2026-01-09"),
            transaction("income", "1200.00", "2026-03-05"),
        ],
        debts=[debt("1000.00", "100.00")],
    )

    assert [point.month for point in history] == ["2026-01", "2026-02", "2026-03"]
    assert history[0].income == Decimal("1000.00")
    assert history[0].expenses == Decimal("200.00")
    assert history[0].balance == Decimal("700.00")
    assert history[2].income == Decimal("1200.00")
    assert history[2].expenses == Decimal("300.00")
    assert history[2].margin == Decimal("800.00")


def test_monthly_history_fills_missing_months_with_zero_values() -> None:
    history = build_monthly_history(
        transactions=[
            transaction("income", "1000.00", "2026-01-05"),
            transaction("income", "1000.00", "2026-03-05"),
        ],
        debts=[],
    )

    missing_month = history[1]
    assert missing_month.month == "2026-02"
    assert missing_month.income == Decimal("0.00")
    assert missing_month.expenses == Decimal("0.00")
    assert missing_month.balance == Decimal("0.00")
    assert missing_month.margin == Decimal("0.00")


def test_monthly_history_preserves_decimal_money_values() -> None:
    history = build_monthly_history(
        transactions=[
            transaction("income", "1234.56", "2026-08-05"),
            transaction("expense", "234.55", "2026-08-06"),
        ],
        debts=[debt("999.99", "33.33")],
    )

    assert history[0].income == Decimal("1234.56")
    assert history[0].expenses == Decimal("234.55")
    assert history[0].balance == Decimal("966.68")


def test_current_month_categories_are_sorted_and_percentualized() -> None:
    categories = build_current_month_categories(
        transactions=[
            transaction("income", "3000.00", "2026-08-05"),
            transaction("expense", "300.00", "2026-08-06", "Moradia"),
            transaction("expense", "100.00", "2026-08-07", "Transporte"),
            transaction("expense", "200.00", "2026-07-07", "Moradia"),
        ],
        current_month="2026-08",
    )

    assert [item.category for item in categories] == ["Moradia", "Transporte"]
    assert categories[0].amount == Decimal("300.00")
    assert categories[0].percentage == Decimal("75.00")
    assert categories[1].amount == Decimal("100.00")
    assert categories[1].percentage == Decimal("25.00")


def test_current_month_categories_return_empty_without_expenses() -> None:
    categories = build_current_month_categories(
        transactions=[transaction("income", "3000.00", "2026-08-05")],
        current_month="2026-08",
    )

    assert categories == []


def test_financial_history_rejects_float_money_values() -> None:
    with pytest.raises(TypeError):
        build_monthly_history(
            transactions=[transaction("income", 1000.0, "2026-08-05")],
            debts=[],
        )

    with pytest.raises(TypeError):
        build_current_month_categories(
            transactions=[transaction("expense", 100.0, "2026-08-05", "Outros")],
            current_month="2026-08",
        )
