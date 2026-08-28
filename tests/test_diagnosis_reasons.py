from decimal import Decimal

from api.analytics.diagnosis_reasons import build_diagnosis_reasons, select_primary_risk
from api.schemas.analysis import (
    FinancialInsight,
    FinancialInsightType,
    FinancialMetrics,
    InsightSeverity,
)
from api.schemas.dashboard import CategorySummary


def metrics() -> FinancialMetrics:
    return FinancialMetrics(
        monthly_income=Decimal("4200.00"),
        monthly_expenses=Decimal("2669.90"),
        monthly_debt_payments=Decimal("1200.00"),
        total_active_debt=Decimal("9300.00"),
        monthly_balance=Decimal("330.10"),
        available_margin=Decimal("330.10"),
        debt_commitment_percentage=Decimal("28.57"),
        expense_commitment_percentage=Decimal("63.57"),
    )


def test_diagnosis_reasons_use_existing_metrics_and_categories() -> None:
    reasons = build_diagnosis_reasons(
        metrics(),
        insights=[],
        categories=[
            CategorySummary(
                category="Moradia",
                amount=Decimal("1450.00"),
                percentage=Decimal("54.31"),
            )
        ],
    )

    assert [reason.title for reason in reasons] == [
        "Saldo mensal positivo",
        "Margem disponivel",
        "Dividas no orcamento",
        "Categoria mais pesada",
    ]
    assert reasons[1].detail == "A margem representa 7.86% da renda."
    assert reasons[3].tone == "attention"


def test_primary_risk_prefers_attention_or_alert_insights() -> None:
    risk = select_primary_risk(
        [
            FinancialInsight(
                type=FinancialInsightType.DOMINANT_EXPENSE_CATEGORY,
                severity=InsightSeverity.INFO,
                title="Categoria dominante no mes",
                message="Mensagem",
            ),
            FinancialInsight(
                type=FinancialInsightType.LOW_AVAILABLE_MARGIN,
                severity=InsightSeverity.ATTENTION,
                title="Margem mensal pequena",
                message="Mensagem",
            ),
        ]
    )

    assert risk == "Margem mensal pequena"
