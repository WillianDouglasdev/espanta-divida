import calendar
from datetime import date
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
from typing import Any, Mapping

from api.schemas.analysis import (
    DebtProjection,
    FinancialDiagnosis,
    FinancialMetrics,
    FinancialStage,
    PurchaseProjection,
    PurchaseProjectionStatus,
    SavingsGoalProjection,
)

MONEY_SCALE = Decimal("0.01")
ZERO = Decimal("0.00")
INITIAL_PURCHASE_TARGET_PERCENTAGE = Decimal("0.40")

PURCHASE_MESSAGES = {
    PurchaseProjectionStatus.NOT_RECOMMENDED: "Seu orcamento atual ainda nao oferece margem suficiente para esta compra.",
    PurchaseProjectionStatus.CAUTION: "A compra pode ser planejada, mas exige atencao a sua margem atual.",
    PurchaseProjectionStatus.VIABLE: "Seu orcamento atual oferece uma margem mais confortavel para perseguir este objetivo.",
}


def calculate_purchase_projection(
    purchase_goal: Mapping[str, Any] | None,
    metrics: FinancialMetrics,
    diagnosis: FinancialDiagnosis,
    start_date: date | None = None,
) -> PurchaseProjection | None:
    if not purchase_goal:
        return None

    reference_date = start_date or date.today()
    target_amount = _money(_decimal(purchase_goal["target_amount"]))
    monthly_saving = _money(_decimal(purchase_goal["monthly_saving"]))
    initial_target_amount = _money(target_amount * INITIAL_PURCHASE_TARGET_PERCENTAGE)
    months_to_initial = _months_needed(initial_target_amount, monthly_saving)
    months_to_full = _months_needed(target_amount, monthly_saving)
    status = _purchase_status(diagnosis.stage, monthly_saving, metrics.available_margin)

    return PurchaseProjection(
        name=str(purchase_goal["name"]),
        target_amount=target_amount,
        monthly_saving=monthly_saving,
        initial_target_amount=initial_target_amount,
        months_to_initial_target=months_to_initial,
        months_to_full_target=months_to_full,
        estimated_initial_date=_estimated_date(reference_date, months_to_initial),
        estimated_full_date=_estimated_date(reference_date, months_to_full),
        pressures_budget=monthly_saving > metrics.available_margin,
        status=status,
        message=PURCHASE_MESSAGES[status],
    )


def calculate_debt_projections(
    debts: list[Mapping[str, Any]],
    start_date: date | None = None,
) -> list[DebtProjection]:
    reference_date = start_date or date.today()
    projections = []

    for debt in debts:
        if debt.get("status") != "active":
            continue

        current_amount = _money(_decimal(debt["current_amount"]))
        monthly_payment = _money(_decimal(debt["monthly_payment"]))
        estimated_months = _months_needed(current_amount, monthly_payment)
        projections.append(
            DebtProjection(
                name=str(debt["name"]),
                current_amount=current_amount,
                monthly_payment=monthly_payment,
                estimated_months=estimated_months,
                estimated_payoff_date=_estimated_date(reference_date, estimated_months),
                is_estimate_available=estimated_months is not None,
            )
        )

    return projections


def calculate_savings_goal_projection(
    savings_goal: Mapping[str, Any] | None,
    start_date: date | None = None,
) -> SavingsGoalProjection | None:
    if not savings_goal:
        return None

    reference_date = start_date or date.today()
    target_amount = _money(_decimal(savings_goal["target_amount"]))
    current_amount = _money(_decimal(savings_goal.get("current_amount", ZERO)))
    monthly_saving = _money(_decimal(savings_goal.get("monthly_saving", ZERO)))
    remaining_amount = _money(max(target_amount - current_amount, ZERO))
    estimated_months = _months_needed(remaining_amount, monthly_saving)

    return SavingsGoalProjection(
        name=str(savings_goal["name"]),
        target_amount=target_amount,
        current_amount=current_amount,
        monthly_saving=monthly_saving,
        remaining_amount=remaining_amount,
        estimated_months=estimated_months,
        estimated_completion_date=_estimated_date(reference_date, estimated_months),
        is_estimate_available=estimated_months is not None,
    )


def _purchase_status(
    stage: FinancialStage,
    monthly_saving: Decimal,
    available_margin: Decimal,
) -> PurchaseProjectionStatus:
    if monthly_saving <= ZERO:
        return PurchaseProjectionStatus.NOT_RECOMMENDED

    pressures_budget = monthly_saving > available_margin

    if stage == FinancialStage.CRITICAL:
        return PurchaseProjectionStatus.NOT_RECOMMENDED
    if stage == FinancialStage.STABILIZATION or pressures_budget:
        return PurchaseProjectionStatus.CAUTION
    return PurchaseProjectionStatus.VIABLE


def _months_needed(amount: Decimal, monthly_amount: Decimal) -> int | None:
    if amount <= ZERO:
        return 0
    if monthly_amount <= ZERO:
        return None
    return int((amount / monthly_amount).to_integral_value(rounding=ROUND_CEILING))


def _estimated_date(start_date: date, months: int | None) -> str | None:
    if months is None:
        return None
    return _add_months(start_date, months).isoformat()


def _add_months(original_date: date, month_offset: int) -> date:
    month_index = original_date.month - 1 + month_offset
    year = original_date.year + month_index // 12
    month = month_index % 12 + 1
    day = min(original_date.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def _money(value: Decimal) -> Decimal:
    return value.quantize(MONEY_SCALE, rounding=ROUND_HALF_UP)


def _decimal(value: Any) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, float):
        raise TypeError("Financial values must not use float.")
    return Decimal(str(value))
