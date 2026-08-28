from decimal import Decimal

import pytest

from api.analytics.financial_metrics import calculate_financial_metrics


def transaction(transaction_type: str, amount: str) -> dict:
    return {
        "transaction_type": transaction_type,
        "amount": Decimal(amount),
    }


def debt(
    current_amount: str,
    monthly_payment: str,
    status: str = "active",
) -> dict:
    return {
        "current_amount": Decimal(current_amount),
        "monthly_payment": Decimal(monthly_payment),
        "status": status,
    }


def test_positive_financial_scenario() -> None:
    metrics = calculate_financial_metrics(
        transactions=[
            transaction("income", "4200.00"),
            transaction("expense", "1800.00"),
        ],
        debts=[debt("3000.00", "500.00")],
    )

    assert metrics.monthly_income == Decimal("4200.00")
    assert metrics.monthly_expenses == Decimal("1800.00")
    assert metrics.monthly_debt_payments == Decimal("500.00")
    assert metrics.total_active_debt == Decimal("3000.00")
    assert metrics.monthly_balance == Decimal("1900.00")
    assert metrics.available_margin == Decimal("1900.00")


def test_negative_balance_scenario() -> None:
    metrics = calculate_financial_metrics(
        transactions=[
            transaction("income", "2000.00"),
            transaction("expense", "1700.00"),
        ],
        debts=[debt("5000.00", "600.00")],
    )

    assert metrics.monthly_balance == Decimal("-300.00")
    assert metrics.available_margin == Decimal("-300.00")


def test_zero_income_keeps_percentages_safe() -> None:
    metrics = calculate_financial_metrics(
        transactions=[transaction("expense", "300.00")],
        debts=[debt("1000.00", "100.00")],
    )

    assert metrics.monthly_income == Decimal("0.00")
    assert metrics.debt_commitment_percentage == Decimal("0.00")
    assert metrics.expense_commitment_percentage == Decimal("0.00")
    assert metrics.monthly_balance == Decimal("-400.00")


def test_no_expenses() -> None:
    metrics = calculate_financial_metrics(
        transactions=[transaction("income", "2500.00")],
        debts=[debt("1000.00", "100.00")],
    )

    assert metrics.monthly_expenses == Decimal("0.00")
    assert metrics.expense_commitment_percentage == Decimal("0.00")
    assert metrics.monthly_balance == Decimal("2400.00")


def test_no_debts() -> None:
    metrics = calculate_financial_metrics(
        transactions=[
            transaction("income", "2500.00"),
            transaction("expense", "700.00"),
        ],
        debts=[],
    )

    assert metrics.monthly_debt_payments == Decimal("0.00")
    assert metrics.total_active_debt == Decimal("0.00")
    assert metrics.debt_commitment_percentage == Decimal("0.00")
    assert metrics.monthly_balance == Decimal("1800.00")


def test_inactive_debts_are_ignored() -> None:
    metrics = calculate_financial_metrics(
        transactions=[transaction("income", "3000.00")],
        debts=[
            debt("1000.00", "100.00", "paid"),
            debt("2000.00", "200.00", "paused"),
            debt("3000.00", "300.00", "active"),
        ],
    )

    assert metrics.total_active_debt == Decimal("3000.00")
    assert metrics.monthly_debt_payments == Decimal("300.00")
    assert metrics.monthly_balance == Decimal("2700.00")


def test_values_with_cents_are_preserved_and_rounded_to_money_scale() -> None:
    metrics = calculate_financial_metrics(
        transactions=[
            transaction("income", "1234.56"),
            transaction("expense", "111.11"),
            transaction("expense", "222.22"),
        ],
        debts=[debt("999.99", "33.33")],
    )

    assert metrics.monthly_expenses == Decimal("333.33")
    assert metrics.monthly_balance == Decimal("867.90")


def test_commitment_percentages_are_calculated_with_two_decimal_places() -> None:
    metrics = calculate_financial_metrics(
        transactions=[
            transaction("income", "3000.00"),
            transaction("expense", "900.00"),
        ],
        debts=[debt("2000.00", "450.00")],
    )

    assert metrics.debt_commitment_percentage == Decimal("15.00")
    assert metrics.expense_commitment_percentage == Decimal("30.00")


def test_percentage_rounds_half_up() -> None:
    metrics = calculate_financial_metrics(
        transactions=[
            transaction("income", "3000.00"),
            transaction("expense", "1000.00"),
        ],
        debts=[debt("1000.00", "1000.00")],
    )

    assert metrics.debt_commitment_percentage == Decimal("33.33")
    assert metrics.expense_commitment_percentage == Decimal("33.33")


def test_float_money_values_are_rejected() -> None:
    with pytest.raises(TypeError):
        calculate_financial_metrics(
            transactions=[{"transaction_type": "income", "amount": 1000.0}],
            debts=[],
        )
