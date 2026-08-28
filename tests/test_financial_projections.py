from datetime import date
from decimal import Decimal

import pytest

from api.analytics.financial_projections import (
    INITIAL_PURCHASE_TARGET_PERCENTAGE,
    calculate_debt_projections,
    calculate_purchase_projection,
    calculate_savings_goal_projection,
)
from api.schemas.analysis import (
    FinancialDiagnosis,
    FinancialMetrics,
    FinancialStage,
    PurchaseProjectionStatus,
)


def metrics(available_margin: str = "500.00") -> FinancialMetrics:
    return FinancialMetrics(
        monthly_income=Decimal("4000.00"),
        monthly_expenses=Decimal("2500.00"),
        monthly_debt_payments=Decimal("500.00"),
        total_active_debt=Decimal("3000.00"),
        monthly_balance=Decimal(available_margin),
        available_margin=Decimal(available_margin),
        debt_commitment_percentage=Decimal("12.50"),
        expense_commitment_percentage=Decimal("62.50"),
    )


def diagnosis(stage: FinancialStage) -> FinancialDiagnosis:
    return FinancialDiagnosis(stage=stage, label=stage.value, summary="Resumo")


def purchase_goal(monthly_saving: str = "250.00") -> dict:
    return {
        "name": "Notebook",
        "target_amount": Decimal("3000.00"),
        "monthly_saving": Decimal(monthly_saving),
    }


def test_purchase_projection_calculates_40_percent_target() -> None:
    projection = calculate_purchase_projection(
        purchase_goal(),
        metrics(),
        diagnosis(FinancialStage.CONTROL),
        date(2026, 8, 24),
    )

    assert projection is not None
    assert projection.initial_target_amount == Decimal("1200.00")
    assert INITIAL_PURCHASE_TARGET_PERCENTAGE == Decimal("0.40")


def test_purchase_projection_calculates_months_to_40_and_100_percent() -> None:
    projection = calculate_purchase_projection(
        purchase_goal("250.00"),
        metrics(),
        diagnosis(FinancialStage.CONTROL),
        date(2026, 8, 24),
    )

    assert projection is not None
    assert projection.months_to_initial_target == 5
    assert projection.months_to_full_target == 12


def test_purchase_projection_rounds_months_up() -> None:
    projection = calculate_purchase_projection(
        purchase_goal("400.00"),
        metrics(),
        diagnosis(FinancialStage.RECOVERY),
        date(2026, 8, 24),
    )

    assert projection is not None
    assert projection.months_to_initial_target == 3
    assert projection.months_to_full_target == 8


def test_purchase_projection_dates_are_approximate_month_offsets() -> None:
    projection = calculate_purchase_projection(
        purchase_goal("250.00"),
        metrics(),
        diagnosis(FinancialStage.CONTROL),
        date(2026, 8, 24),
    )

    assert projection is not None
    assert projection.estimated_initial_date == "2027-01-24"
    assert projection.estimated_full_date == "2027-08-24"


def test_purchase_projection_handles_end_of_month_dates() -> None:
    projection = calculate_purchase_projection(
        purchase_goal("1200.00"),
        metrics(),
        diagnosis(FinancialStage.CONTROL),
        date(2026, 1, 31),
    )

    assert projection is not None
    assert projection.estimated_initial_date == "2026-02-28"


def test_purchase_projection_detects_budget_pressure() -> None:
    projection = calculate_purchase_projection(
        purchase_goal("600.00"),
        metrics(available_margin="500.00"),
        diagnosis(FinancialStage.RECOVERY),
        date(2026, 8, 24),
    )

    assert projection is not None
    assert projection.pressures_budget is True
    assert projection.status == PurchaseProjectionStatus.CAUTION


@pytest.mark.parametrize(
    ("stage", "expected_status"),
    [
        (FinancialStage.CRITICAL, PurchaseProjectionStatus.NOT_RECOMMENDED),
        (FinancialStage.STABILIZATION, PurchaseProjectionStatus.CAUTION),
        (FinancialStage.CONTROL, PurchaseProjectionStatus.VIABLE),
        (FinancialStage.RECOVERY, PurchaseProjectionStatus.VIABLE),
    ],
)
def test_purchase_status_by_financial_stage(
    stage: FinancialStage,
    expected_status: PurchaseProjectionStatus,
) -> None:
    projection = calculate_purchase_projection(
        purchase_goal(),
        metrics(available_margin="500.00"),
        diagnosis(stage),
        date(2026, 8, 24),
    )

    assert projection is not None
    assert projection.status == expected_status


def test_purchase_projection_with_zero_margin_is_not_viable_when_saving_is_positive() -> None:
    projection = calculate_purchase_projection(
        purchase_goal("100.00"),
        metrics(available_margin="0.00"),
        diagnosis(FinancialStage.CONTROL),
        date(2026, 8, 24),
    )

    assert projection is not None
    assert projection.status == PurchaseProjectionStatus.CAUTION


@pytest.mark.parametrize("monthly_saving", ["0.00", "-50.00"])
def test_purchase_projection_with_invalid_monthly_saving_has_no_estimated_months(
    monthly_saving: str,
) -> None:
    projection = calculate_purchase_projection(
        purchase_goal(monthly_saving),
        metrics(),
        diagnosis(FinancialStage.CONTROL),
        date(2026, 8, 24),
    )

    assert projection is not None
    assert projection.months_to_initial_target is None
    assert projection.months_to_full_target is None
    assert projection.status == PurchaseProjectionStatus.NOT_RECOMMENDED


def test_debt_projection_estimates_months_and_date() -> None:
    projections = calculate_debt_projections(
        [
            {
                "name": "Cartao",
                "current_amount": Decimal("1000.00"),
                "monthly_payment": Decimal("300.00"),
                "status": "active",
            }
        ],
        date(2026, 8, 24),
    )

    assert projections[0].estimated_months == 4
    assert projections[0].estimated_payoff_date == "2026-12-24"
    assert projections[0].is_estimate_available is True


def test_debt_projection_with_zero_payment_is_unavailable() -> None:
    projections = calculate_debt_projections(
        [
            {
                "name": "Cartao",
                "current_amount": Decimal("1000.00"),
                "monthly_payment": Decimal("0.00"),
                "status": "active",
            }
        ],
        date(2026, 8, 24),
    )

    assert projections[0].estimated_months is None
    assert projections[0].estimated_payoff_date is None
    assert projections[0].is_estimate_available is False


def test_debt_projection_ignores_inactive_debts() -> None:
    projections = calculate_debt_projections(
        [
            {
                "name": "Paga",
                "current_amount": Decimal("1000.00"),
                "monthly_payment": Decimal("300.00"),
                "status": "paid",
            }
        ],
        date(2026, 8, 24),
    )

    assert projections == []


def test_savings_goal_projection_uses_remaining_amount() -> None:
    projection = calculate_savings_goal_projection(
        {
            "name": "Reserva",
            "target_amount": Decimal("1500.00"),
            "current_amount": Decimal("500.00"),
            "monthly_saving": Decimal("250.00"),
        },
        date(2026, 8, 24),
    )

    assert projection is not None
    assert projection.remaining_amount == Decimal("1000.00")
    assert projection.estimated_months == 4
    assert projection.estimated_completion_date == "2026-12-24"


def test_savings_goal_projection_with_zero_monthly_saving_is_unavailable() -> None:
    projection = calculate_savings_goal_projection(
        {
            "name": "Reserva",
            "target_amount": Decimal("1500.00"),
            "current_amount": Decimal("500.00"),
            "monthly_saving": Decimal("0.00"),
        },
        date(2026, 8, 24),
    )

    assert projection is not None
    assert projection.estimated_months is None
    assert projection.estimated_completion_date is None
    assert projection.is_estimate_available is False


def test_float_money_values_are_rejected_in_projections() -> None:
    with pytest.raises(TypeError):
        calculate_purchase_projection(
            {"name": "Notebook", "target_amount": 3000.0, "monthly_saving": Decimal("250.00")},
            metrics(),
            diagnosis(FinancialStage.CONTROL),
            date(2026, 8, 24),
        )
