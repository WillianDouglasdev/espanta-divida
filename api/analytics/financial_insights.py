from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Mapping

from api.schemas.analysis import (
    FinancialInsight,
    FinancialInsightType,
    FinancialMetrics,
    InsightSeverity,
)

PERCENT_SCALE = Decimal("0.01")
ZERO = Decimal("0.00")

MAX_DASHBOARD_INSIGHTS = 4
HIGH_EXPENSE_COMMITMENT_PERCENTAGE = Decimal("80")
HIGH_DEBT_COMMITMENT_PERCENTAGE = Decimal("30")
LOW_MARGIN_PERCENTAGE = Decimal("10")
DOMINANT_CATEGORY_PERCENTAGE = Decimal("30")
CATEGORY_INCREASE_PERCENTAGE = Decimal("25")
MIN_CATEGORY_AMOUNT_FOR_INCREASE = Decimal("100.00")
POSITIVE_EXPENSE_REDUCTION_PERCENTAGE = Decimal("10")

SEVERITY_ORDER = {
    InsightSeverity.ALERT: 0,
    InsightSeverity.ATTENTION: 1,
    InsightSeverity.INFO: 2,
}

TYPE_PRIORITY = {
    FinancialInsightType.MONTHLY_DEFICIT: 0,
    FinancialInsightType.HIGH_DEBT_COMMITMENT: 1,
    FinancialInsightType.HIGH_EXPENSE_COMMITMENT: 2,
    FinancialInsightType.LOW_AVAILABLE_MARGIN: 3,
    FinancialInsightType.PURCHASE_GOAL_PRESSURE: 4,
    FinancialInsightType.EXPENSE_CATEGORY_INCREASE: 5,
    FinancialInsightType.DOMINANT_EXPENSE_CATEGORY: 6,
    FinancialInsightType.POSITIVE_EXPENSE_TREND: 7,
}


def generate_financial_insights(
    metrics: FinancialMetrics,
    transactions: list[Mapping[str, Any]],
    purchase_goal: Mapping[str, Any] | None = None,
    max_insights: int = MAX_DASHBOARD_INSIGHTS,
) -> list[FinancialInsight]:
    current_period = _latest_period(transactions)
    previous_period = _previous_period(current_period) if current_period else None
    current_transactions = _transactions_for_period(transactions, current_period)
    previous_transactions = _transactions_for_period(transactions, previous_period)

    insights = [
        * _monthly_deficit(metrics),
        * _high_expense_commitment(metrics),
        * _high_debt_commitment(metrics),
        * _low_available_margin(metrics),
        * _dominant_expense_category(current_transactions, metrics),
        * _expense_category_increase(current_transactions, previous_transactions),
        * _positive_expense_trend(metrics, previous_transactions),
        * _purchase_goal_pressure(metrics, purchase_goal),
    ]

    ordered = sorted(
        insights,
        key=lambda insight: (
            SEVERITY_ORDER[insight.severity],
            TYPE_PRIORITY[insight.type],
        ),
    )
    return ordered[:max_insights]


def _monthly_deficit(metrics: FinancialMetrics) -> list[FinancialInsight]:
    if metrics.monthly_balance >= ZERO:
        return []
    return [
        FinancialInsight(
            type=FinancialInsightType.MONTHLY_DEFICIT,
            severity=InsightSeverity.ALERT,
            title="Seu mes esta no negativo",
            message="Seus compromissos mensais estao acima da sua renda neste periodo.",
            metadata={"monthly_balance": metrics.monthly_balance},
        )
    ]


def _high_expense_commitment(metrics: FinancialMetrics) -> list[FinancialInsight]:
    if (
        metrics.monthly_balance < ZERO
        or metrics.expense_commitment_percentage < HIGH_EXPENSE_COMMITMENT_PERCENTAGE
    ):
        return []
    return [
        FinancialInsight(
            type=FinancialInsightType.HIGH_EXPENSE_COMMITMENT,
            severity=InsightSeverity.ATTENTION,
            title="Despesas consumindo muita renda",
            message="Suas despesas ocupam uma parte alta da renda neste mes.",
            metadata={"percentage": metrics.expense_commitment_percentage},
        )
    ]


def _high_debt_commitment(metrics: FinancialMetrics) -> list[FinancialInsight]:
    if metrics.debt_commitment_percentage < HIGH_DEBT_COMMITMENT_PERCENTAGE:
        return []
    return [
        FinancialInsight(
            type=FinancialInsightType.HIGH_DEBT_COMMITMENT,
            severity=InsightSeverity.ATTENTION,
            title="Dividas pressionando o orcamento",
            message="Os pagamentos mensais de dividas estao consumindo uma fatia relevante da renda.",
            metadata={"percentage": metrics.debt_commitment_percentage},
        )
    ]


def _low_available_margin(metrics: FinancialMetrics) -> list[FinancialInsight]:
    if metrics.monthly_balance < ZERO:
        return []

    margin_percentage = _percentage(metrics.available_margin, metrics.monthly_income)
    if margin_percentage >= LOW_MARGIN_PERCENTAGE:
        return []

    return [
        FinancialInsight(
            type=FinancialInsightType.LOW_AVAILABLE_MARGIN,
            severity=InsightSeverity.ATTENTION,
            title="Margem mensal pequena",
            message="Seu mes esta positivo, mas a margem disponivel ainda e baixa.",
            metadata={"margin_percentage": margin_percentage},
        )
    ]


def _dominant_expense_category(
    current_transactions: list[Mapping[str, Any]],
    metrics: FinancialMetrics,
) -> list[FinancialInsight]:
    if metrics.monthly_expenses <= ZERO:
        return []

    totals = _expense_totals_by_category(current_transactions)
    if not totals:
        return []

    category, amount = max(totals.items(), key=lambda item: item[1])
    percentage = _percentage(amount, metrics.monthly_expenses)
    if percentage < DOMINANT_CATEGORY_PERCENTAGE:
        return []

    return [
        FinancialInsight(
            type=FinancialInsightType.DOMINANT_EXPENSE_CATEGORY,
            severity=InsightSeverity.INFO,
            title="Categoria dominante no mes",
            message=f"{category} representa a maior parte dos seus gastos neste mes.",
            metadata={
                "category": category,
                "amount": amount,
                "percentage": percentage,
            },
        )
    ]


def _expense_category_increase(
    current_transactions: list[Mapping[str, Any]],
    previous_transactions: list[Mapping[str, Any]],
) -> list[FinancialInsight]:
    current_totals = _expense_totals_by_category(current_transactions)
    previous_totals = _expense_totals_by_category(previous_transactions)
    candidates = []

    for category, current_amount in current_totals.items():
        previous_amount = previous_totals.get(category, ZERO)
        if previous_amount < MIN_CATEGORY_AMOUNT_FOR_INCREASE:
            continue

        increase_percentage = _percentage(current_amount - previous_amount, previous_amount)
        if increase_percentage >= CATEGORY_INCREASE_PERCENTAGE:
            candidates.append((category, current_amount, previous_amount, increase_percentage))

    if not candidates:
        return []

    category, current_amount, previous_amount, increase_percentage = max(
        candidates,
        key=lambda item: item[3],
    )
    return [
        FinancialInsight(
            type=FinancialInsightType.EXPENSE_CATEGORY_INCREASE,
            severity=InsightSeverity.ATTENTION,
            title="Uma categoria subiu",
            message=f"Os gastos em {category} aumentaram em relacao ao mes anterior.",
            metadata={
                "category": category,
                "current_amount": current_amount,
                "previous_amount": previous_amount,
                "increase_percentage": increase_percentage,
            },
        )
    ]


def _positive_expense_trend(
    metrics: FinancialMetrics,
    previous_transactions: list[Mapping[str, Any]],
) -> list[FinancialInsight]:
    previous_expenses = _sum_values(_expense_totals_by_category(previous_transactions).values())
    if previous_expenses <= ZERO:
        return []

    reduction_percentage = _percentage(previous_expenses - metrics.monthly_expenses, previous_expenses)
    if reduction_percentage < POSITIVE_EXPENSE_REDUCTION_PERCENTAGE:
        return []

    return [
        FinancialInsight(
            type=FinancialInsightType.POSITIVE_EXPENSE_TREND,
            severity=InsightSeverity.INFO,
            title="Despesas em queda",
            message="Suas despesas totais reduziram em relacao ao mes anterior.",
            metadata={
                "previous_expenses": previous_expenses,
                "current_expenses": metrics.monthly_expenses,
                "reduction_percentage": reduction_percentage,
            },
        )
    ]


def _purchase_goal_pressure(
    metrics: FinancialMetrics,
    purchase_goal: Mapping[str, Any] | None,
) -> list[FinancialInsight]:
    if not purchase_goal:
        return []

    monthly_saving = _decimal(purchase_goal.get("monthly_saving", ZERO))
    if monthly_saving <= metrics.available_margin:
        return []

    return [
        FinancialInsight(
            type=FinancialInsightType.PURCHASE_GOAL_PRESSURE,
            severity=InsightSeverity.ATTENTION,
            title="Compra planejada pressiona a margem",
            message="Seu objetivo atual exige uma economia mensal maior que sua margem disponivel.",
            metadata={
                "monthly_saving": monthly_saving,
                "available_margin": metrics.available_margin,
            },
        )
    ]


def _transactions_for_period(
    transactions: list[Mapping[str, Any]],
    period: str | None,
) -> list[Mapping[str, Any]]:
    if period is None:
        return []
    return [
        transaction
        for transaction in transactions
        if _period_from_date(transaction["transaction_date"]) == period
    ]


def _expense_totals_by_category(
    transactions: list[Mapping[str, Any]],
) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = {}
    for transaction in transactions:
        if transaction.get("transaction_type") != "expense":
            continue
        category = str(transaction.get("category") or "Outros")
        totals[category] = totals.get(category, ZERO) + _decimal(transaction.get("amount", ZERO))
    return {category: _money(amount) for category, amount in totals.items()}


def _latest_period(transactions: list[Mapping[str, Any]]) -> str | None:
    if not transactions:
        return None
    latest_date = max(_as_date(transaction["transaction_date"]) for transaction in transactions)
    return latest_date.strftime("%Y-%m")


def _previous_period(period: str | None) -> str | None:
    if period is None:
        return None
    year_text, month_text = period.split("-")
    year = int(year_text)
    month = int(month_text)
    if month == 1:
        return f"{year - 1}-12"
    return f"{year}-{month - 1:02d}"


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


def _sum_values(values: Any) -> Decimal:
    total = ZERO
    for value in values:
        total += _decimal(value)
    return _money(total)


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _decimal(value: Any) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, float):
        raise TypeError("Financial values must not use float.")
    return Decimal(str(value))
