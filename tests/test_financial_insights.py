from datetime import date
from decimal import Decimal

from api.analytics.financial_insights import (
    HIGH_DEBT_COMMITMENT_PERCENTAGE,
    HIGH_EXPENSE_COMMITMENT_PERCENTAGE,
    MAX_DASHBOARD_INSIGHTS,
    generate_financial_insights,
)
from api.schemas.analysis import FinancialInsightType, FinancialMetrics, InsightSeverity


def metrics(
    income: str = "4000.00",
    expenses: str = "2000.00",
    debt_payments: str = "400.00",
    active_debt: str = "3000.00",
    balance: str = "1600.00",
    debt_percentage: str = "10.00",
    expense_percentage: str = "50.00",
) -> FinancialMetrics:
    return FinancialMetrics(
        monthly_income=Decimal(income),
        monthly_expenses=Decimal(expenses),
        monthly_debt_payments=Decimal(debt_payments),
        total_active_debt=Decimal(active_debt),
        monthly_balance=Decimal(balance),
        available_margin=Decimal(balance),
        debt_commitment_percentage=Decimal(debt_percentage),
        expense_commitment_percentage=Decimal(expense_percentage),
    )


def transaction(
    amount: str,
    category: str,
    period: str = "2026-08",
    transaction_type: str = "expense",
) -> dict:
    return {
        "transaction_type": transaction_type,
        "amount": Decimal(amount),
        "category": category,
        "transaction_date": date.fromisoformat(f"{period}-10"),
    }


def insight_types(insights) -> list[FinancialInsightType]:
    return [insight.type for insight in insights]


def test_monthly_deficit_generates_alert() -> None:
    insights = generate_financial_insights(
        metrics(balance="-100.00"),
        [transaction("1000.00", "Moradia")],
    )

    assert insights[0].type == FinancialInsightType.MONTHLY_DEFICIT
    assert insights[0].severity == InsightSeverity.ALERT


def test_high_expense_commitment_generates_attention() -> None:
    insights = generate_financial_insights(
        metrics(expense_percentage="80.00"),
        [transaction("3200.00", "Moradia")],
    )

    assert FinancialInsightType.HIGH_EXPENSE_COMMITMENT in insight_types(insights)
    assert HIGH_EXPENSE_COMMITMENT_PERCENTAGE == Decimal("80")


def test_high_expense_commitment_is_skipped_when_month_is_negative() -> None:
    insights = generate_financial_insights(
        metrics(balance="-100.00", expense_percentage="90.00"),
        [transaction("3600.00", "Moradia")],
    )

    assert FinancialInsightType.MONTHLY_DEFICIT in insight_types(insights)
    assert FinancialInsightType.HIGH_EXPENSE_COMMITMENT not in insight_types(insights)


def test_high_debt_commitment_generates_attention() -> None:
    insights = generate_financial_insights(
        metrics(debt_percentage="30.00"),
        [transaction("1000.00", "Moradia")],
    )

    assert FinancialInsightType.HIGH_DEBT_COMMITMENT in insight_types(insights)
    assert HIGH_DEBT_COMMITMENT_PERCENTAGE == Decimal("30")


def test_low_available_margin_generates_attention() -> None:
    insights = generate_financial_insights(
        metrics(income="4000.00", balance="200.00"),
        [transaction("2000.00", "Moradia")],
    )

    assert FinancialInsightType.LOW_AVAILABLE_MARGIN in insight_types(insights)


def test_dominant_expense_category_generates_info() -> None:
    insights = generate_financial_insights(
        metrics(expenses="1000.00", expense_percentage="25.00"),
        [
            transaction("700.00", "Moradia"),
            transaction("300.00", "Alimentacao"),
        ],
    )
    dominant = next(
        insight
        for insight in insights
        if insight.type == FinancialInsightType.DOMINANT_EXPENSE_CATEGORY
    )

    assert dominant.severity == InsightSeverity.INFO
    assert dominant.metadata["category"] == "Moradia"
    assert dominant.metadata["percentage"] == Decimal("70.00")


def test_expense_category_increase_generates_attention() -> None:
    insights = generate_financial_insights(
        metrics(expenses="500.00"),
        [
            transaction("500.00", "Alimentacao", "2026-08"),
            transaction("300.00", "Alimentacao", "2026-07"),
        ],
    )

    assert FinancialInsightType.EXPENSE_CATEGORY_INCREASE in insight_types(insights)


def test_small_previous_category_amount_does_not_generate_increase() -> None:
    insights = generate_financial_insights(
        metrics(expenses="50.00"),
        [
            transaction("50.00", "Lazer", "2026-08"),
            transaction("20.00", "Lazer", "2026-07"),
        ],
    )

    assert FinancialInsightType.EXPENSE_CATEGORY_INCREASE not in insight_types(insights)


def test_positive_expense_trend_generates_info() -> None:
    insights = generate_financial_insights(
        metrics(expenses="800.00"),
        [
            transaction("800.00", "Moradia", "2026-08"),
            transaction("1000.00", "Moradia", "2026-07"),
        ],
    )

    assert FinancialInsightType.POSITIVE_EXPENSE_TREND in insight_types(insights)


def test_purchase_goal_pressure_generates_attention() -> None:
    insights = generate_financial_insights(
        metrics(balance="250.00"),
        [transaction("2000.00", "Moradia")],
        purchase_goal={"monthly_saving": Decimal("300.00")},
    )

    assert FinancialInsightType.PURCHASE_GOAL_PRESSURE in insight_types(insights)


def test_no_insight_when_conditions_are_not_met() -> None:
    insights = generate_financial_insights(
        metrics(
            expenses="500.00",
            balance="3000.00",
            debt_percentage="0.00",
            expense_percentage="12.50",
        ),
        [
            transaction("125.00", "Moradia", "2026-08"),
            transaction("125.00", "Alimentacao", "2026-08"),
            transaction("125.00", "Transporte", "2026-08"),
            transaction("125.00", "Saude", "2026-08"),
            transaction("500.00", "Moradia", "2026-07"),
        ],
        purchase_goal={"monthly_saving": Decimal("100.00")},
    )

    assert insights == []


def test_insights_are_ordered_by_severity_and_priority() -> None:
    insights = generate_financial_insights(
        metrics(
            expenses="3500.00",
            balance="-100.00",
            debt_percentage="30.00",
            expense_percentage="87.50",
        ),
        [
            transaction("3000.00", "Moradia", "2026-08"),
            transaction("500.00", "Alimentacao", "2026-08"),
            transaction("1000.00", "Moradia", "2026-07"),
        ],
        purchase_goal={"monthly_saving": Decimal("300.00")},
    )

    assert insights[0].severity == InsightSeverity.ALERT
    assert insights[0].type == FinancialInsightType.MONTHLY_DEFICIT
    assert all(
        insights[index].severity <= insights[index + 1].severity
        for index in range(len(insights) - 1)
    )


def test_dashboard_insight_limit_is_applied() -> None:
    insights = generate_financial_insights(
        metrics(
            income="4000.00",
            expenses="3600.00",
            debt_payments="1200.00",
            balance="-800.00",
            debt_percentage="30.00",
            expense_percentage="90.00",
        ),
        [
            transaction("2600.00", "Moradia", "2026-08"),
            transaction("1000.00", "Alimentacao", "2026-08"),
            transaction("1000.00", "Moradia", "2026-07"),
        ],
        purchase_goal={"monthly_saving": Decimal("300.00")},
    )

    assert len(insights) == MAX_DASHBOARD_INSIGHTS
