from decimal import Decimal, ROUND_HALF_UP

from api.schemas.analysis import FinancialDiagnosis, FinancialMetrics, FinancialStage

PERCENT_SCALE = Decimal("0.01")
ZERO = Decimal("0.00")

# Limiares heuristicos da demo. Eles priorizam leitura simples em entrevista,
# nao representam regra financeira oficial.
LOW_MARGIN_PERCENTAGE = Decimal("10")
HEALTHY_MARGIN_PERCENTAGE = Decimal("20")
HIGH_DEBT_COMMITMENT_PERCENTAGE = Decimal("30")
LOW_DEBT_COMMITMENT_PERCENTAGE = Decimal("15")


def diagnose_financial_situation(metrics: FinancialMetrics) -> FinancialDiagnosis:
    margin_percentage = _margin_percentage(metrics)

    if _is_critical(metrics):
        return FinancialDiagnosis(
            stage=FinancialStage.CRITICAL,
            label="Critico",
            summary="Sua renda atual nao cobre todos os compromissos mensais.",
        )

    if _is_stabilization(metrics, margin_percentage):
        return FinancialDiagnosis(
            stage=FinancialStage.STABILIZATION,
            label="Estabilizacao",
            summary="Seu orcamento esta positivo, mas ainda existe pouca margem financeira.",
        )

    if _is_recovery(metrics, margin_percentage):
        return FinancialDiagnosis(
            stage=FinancialStage.RECOVERY,
            label="Recuperacao",
            summary="Voce possui uma margem mais confortavel para continuar reduzindo dividas e construindo reserva.",
        )

    return FinancialDiagnosis(
        stage=FinancialStage.CONTROL,
        label="Controle",
        summary="Seu orcamento apresenta uma margem positiva e maior equilibrio.",
    )


def _is_critical(metrics: FinancialMetrics) -> bool:
    has_commitments = (
        metrics.monthly_expenses > ZERO
        or metrics.monthly_debt_payments > ZERO
    )
    return metrics.monthly_balance < ZERO or (
        metrics.monthly_income <= ZERO and has_commitments
    )


def _is_stabilization(
    metrics: FinancialMetrics,
    margin_percentage: Decimal,
) -> bool:
    no_income_and_no_activity = (
        metrics.monthly_income <= ZERO
        and metrics.monthly_expenses == ZERO
        and metrics.monthly_debt_payments == ZERO
    )
    return (
        no_income_and_no_activity
        or margin_percentage < LOW_MARGIN_PERCENTAGE
        or metrics.debt_commitment_percentage >= HIGH_DEBT_COMMITMENT_PERCENTAGE
    )


def _is_recovery(
    metrics: FinancialMetrics,
    margin_percentage: Decimal,
) -> bool:
    return (
        margin_percentage >= HEALTHY_MARGIN_PERCENTAGE
        and metrics.debt_commitment_percentage <= LOW_DEBT_COMMITMENT_PERCENTAGE
    )


def _margin_percentage(metrics: FinancialMetrics) -> Decimal:
    if metrics.monthly_income <= ZERO:
        return ZERO
    return (
        (metrics.available_margin / metrics.monthly_income) * Decimal("100")
    ).quantize(PERCENT_SCALE, rounding=ROUND_HALF_UP)
