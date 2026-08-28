from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Mapping

from api.schemas.analysis import FinancialMetrics

MONEY_SCALE = Decimal("0.01")
PERCENT_SCALE = Decimal("0.01")
ZERO = Decimal("0.00")


def calculate_financial_metrics(
    transactions: list[Mapping[str, Any]],
    debts: list[Mapping[str, Any]],
) -> FinancialMetrics:
    monthly_income = _sum_transactions(transactions, "income")
    monthly_expenses = _sum_transactions(transactions, "expense")
    active_debts = [debt for debt in debts if debt.get("status") == "active"]
    monthly_debt_payments = _sum_values(active_debts, "monthly_payment")
    total_active_debt = _sum_values(active_debts, "current_amount")

    # No schema atual, o pagamento mensal da divida vive em debts.monthly_payment.
    # O seed nao duplica esses pagamentos em transactions, entao eles entram uma vez aqui.
    monthly_balance = _money(monthly_income - monthly_expenses - monthly_debt_payments)

    return FinancialMetrics(
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        monthly_debt_payments=monthly_debt_payments,
        total_active_debt=total_active_debt,
        monthly_balance=monthly_balance,
        available_margin=monthly_balance,
        debt_commitment_percentage=_percentage(monthly_debt_payments, monthly_income),
        expense_commitment_percentage=_percentage(monthly_expenses, monthly_income),
    )


def _sum_transactions(
    transactions: list[Mapping[str, Any]],
    transaction_type: str,
) -> Decimal:
    selected = [
        transaction
        for transaction in transactions
        if transaction.get("transaction_type") == transaction_type
    ]
    return _sum_values(selected, "amount")


def _sum_values(items: list[Mapping[str, Any]], field_name: str) -> Decimal:
    total = ZERO
    for item in items:
        total += _decimal(item.get(field_name, ZERO))
    return _money(total)


def _percentage(part: Decimal, total: Decimal) -> Decimal:
    if total <= ZERO:
        return ZERO
    return ((part / total) * Decimal("100")).quantize(PERCENT_SCALE, rounding=ROUND_HALF_UP)


def _money(value: Decimal) -> Decimal:
    return value.quantize(MONEY_SCALE, rounding=ROUND_HALF_UP)


def _decimal(value: Any) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, float):
        raise TypeError("Financial values must not use float.")
    return Decimal(str(value))
