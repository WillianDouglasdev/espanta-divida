from decimal import Decimal

from api.schemas.analysis import FinancialInsight, FinancialMetrics, InsightSeverity
from api.schemas.dashboard import CategorySummary, DiagnosisReason

LOW_MARGIN_PERCENTAGE = Decimal("10")
HIGH_DEBT_COMMITMENT_PERCENTAGE = Decimal("30")
DOMINANT_CATEGORY_PERCENTAGE = Decimal("30")
ZERO = Decimal("0.00")


def build_diagnosis_reasons(
    metrics: FinancialMetrics,
    insights: list[FinancialInsight],
    categories: list[CategorySummary],
) -> list[DiagnosisReason]:
    reasons = [
        _balance_reason(metrics),
        _margin_reason(metrics),
        _debt_reason(metrics),
        _category_reason(categories),
    ]
    return [reason for reason in reasons if reason is not None][:4]


def select_primary_risk(insights: list[FinancialInsight]) -> str | None:
    for insight in insights:
        if insight.severity in {InsightSeverity.ALERT, InsightSeverity.ATTENTION}:
            return insight.title
    return insights[0].title if insights else None


def _balance_reason(metrics: FinancialMetrics) -> DiagnosisReason:
    if metrics.monthly_balance >= ZERO:
        return DiagnosisReason(
            title="Saldo mensal positivo",
            detail="A renda do mes cobre despesas e pagamentos de dividas.",
            tone="positive",
        )
    return DiagnosisReason(
        title="Saldo mensal negativo",
        detail="Os compromissos do mes passam da renda disponivel.",
        tone="alert",
    )


def _margin_reason(metrics: FinancialMetrics) -> DiagnosisReason | None:
    if metrics.monthly_income <= ZERO:
        return None
    percentage = _percentage_text(metrics.available_margin, metrics.monthly_income)
    tone = "attention" if metrics.available_margin > ZERO and Decimal(percentage) < LOW_MARGIN_PERCENTAGE else "info"
    if metrics.available_margin <= ZERO:
        tone = "alert"
    return DiagnosisReason(
        title="Margem disponivel",
        detail=f"A margem representa {percentage}% da renda.",
        tone=tone,
    )


def _debt_reason(metrics: FinancialMetrics) -> DiagnosisReason | None:
    if metrics.monthly_income <= ZERO or metrics.monthly_debt_payments <= ZERO:
        return None
    percentage = _percentage_text(metrics.monthly_debt_payments, metrics.monthly_income)
    tone = "attention" if Decimal(percentage) >= HIGH_DEBT_COMMITMENT_PERCENTAGE else "info"
    return DiagnosisReason(
        title="Dividas no orcamento",
        detail=f"Pagamentos de dividas comprometem {percentage}% da renda.",
        tone=tone,
    )


def _category_reason(categories: list[CategorySummary]) -> DiagnosisReason | None:
    if not categories:
        return None
    category = categories[0]
    tone = "attention" if category.percentage >= DOMINANT_CATEGORY_PERCENTAGE else "info"
    return DiagnosisReason(
        title="Categoria mais pesada",
        detail=f"{category.category} representa {category.percentage}% das despesas.",
        tone=tone,
    )


def _percentage_text(part: Decimal, total: Decimal) -> str:
    if total <= ZERO:
        return "0.00"
    return str(((part / total) * Decimal("100")).quantize(Decimal("0.01")))
