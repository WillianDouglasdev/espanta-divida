from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Mapping

from api.analytics.financial_metrics import calculate_financial_metrics
from api.schemas.dashboard import CategorySummary, MonthlyHistoryPoint

PERCENT_SCALE = Decimal("0.01")
ZERO = Decimal("0.00")
MONTH_LABELS = {
    1: "Jan",
    2: "Fev",
    3: "Mar",
    4: "Abr",
    5: "Mai",
    6: "Jun",
    7: "Jul",
    8: "Ago",
    9: "Set",
    10: "Out",
    11: "Nov",
    12: "Dez",
}


def build_monthly_history(
    transactions: list[Mapping[str, Any]],
    debts: list[Mapping[str, Any]],
) -> list[MonthlyHistoryPoint]:
    if not transactions:
        return []

    months = _month_range(_first_month(transactions), _last_month(transactions))
    points = []

    for month in months:
        monthly_transactions = [
            transaction
            for transaction in transactions
            if _period_from_date(transaction["transaction_date"]) == month
        ]
        metrics = calculate_financial_metrics(monthly_transactions, debts)
        points.append(
            MonthlyHistoryPoint(
                month=month,
                label=_label_for_month(month),
                income=metrics.monthly_income,
                expenses=metrics.monthly_expenses,
                balance=metrics.monthly_balance,
                margin=metrics.available_margin,
            )
        )

    return points


def build_current_month_categories(
    transactions: list[Mapping[str, Any]],
    current_month: str,
) -> list[CategorySummary]:
    current_transactions = [
        transaction
        for transaction in transactions
        if _period_from_date(transaction["transaction_date"]) == current_month
        and transaction.get("transaction_type") == "expense"
    ]
    totals: dict[str, Decimal] = {}

    for transaction in current_transactions:
        category = str(transaction.get("category") or "Outros")
        totals[category] = totals.get(category, ZERO) + _decimal(transaction["amount"])

    total_expenses = sum(totals.values(), ZERO)
    if total_expenses <= ZERO:
        return []

    summaries = [
        CategorySummary(
            category=category,
            amount=_money(amount),
            percentage=_percentage(amount, total_expenses),
        )
        for category, amount in totals.items()
    ]
    return sorted(summaries, key=lambda item: item.amount, reverse=True)


def _first_month(transactions: list[Mapping[str, Any]]) -> str:
    first_date = min(_as_date(transaction["transaction_date"]) for transaction in transactions)
    return first_date.strftime("%Y-%m")


def _last_month(transactions: list[Mapping[str, Any]]) -> str:
    latest_date = max(_as_date(transaction["transaction_date"]) for transaction in transactions)
    return latest_date.strftime("%Y-%m")


def _month_range(start_month: str, end_month: str) -> list[str]:
    start_year, start_month_number = _split_month(start_month)
    end_year, end_month_number = _split_month(end_month)
    months = []
    year = start_year
    month = start_month_number

    while (year, month) <= (end_year, end_month_number):
        months.append(f"{year}-{month:02d}")
        month += 1
        if month == 13:
            month = 1
            year += 1

    return months


def _split_month(month: str) -> tuple[int, int]:
    year_text, month_text = month.split("-")
    return int(year_text), int(month_text)


def _label_for_month(month: str) -> str:
    _, month_number = _split_month(month)
    return MONTH_LABELS[month_number]


def _period_from_date(value: Any) -> str:
    return _as_date(value).strftime("%Y-%m")


def _as_date(value: Any) -> date:
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def _percentage(part: Decimal, total: Decimal) -> Decimal:
    if total <= ZERO:
        return ZERO
    return ((part / total) * Decimal("100")).quantize(PERCENT_SCALE, rounding=ROUND_HALF_UP)


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _decimal(value: Any) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, float):
        raise TypeError("Financial values must not use float.")
    return Decimal(str(value))
