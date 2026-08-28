from decimal import Decimal

from api.analytics.financial_diagnosis import (
    HIGH_DEBT_COMMITMENT_PERCENTAGE,
    HEALTHY_MARGIN_PERCENTAGE,
    LOW_DEBT_COMMITMENT_PERCENTAGE,
    LOW_MARGIN_PERCENTAGE,
    diagnose_financial_situation,
)
from api.schemas.analysis import FinancialMetrics, FinancialStage


def metrics(
    income: str,
    expenses: str,
    debt_payments: str,
    balance: str,
    debt_percentage: str,
) -> FinancialMetrics:
    return FinancialMetrics(
        monthly_income=Decimal(income),
        monthly_expenses=Decimal(expenses),
        monthly_debt_payments=Decimal(debt_payments),
        total_active_debt=Decimal("1000.00") if Decimal(debt_payments) > 0 else Decimal("0.00"),
        monthly_balance=Decimal(balance),
        available_margin=Decimal(balance),
        debt_commitment_percentage=Decimal(debt_percentage),
        expense_commitment_percentage=Decimal("0.00"),
    )


def test_critical_by_negative_balance() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("3000.00", "2600.00", "600.00", "-200.00", "20.00")
    )

    assert diagnosis.stage == FinancialStage.CRITICAL
    assert diagnosis.label == "Critico"


def test_critical_with_zero_income_and_expenses() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("0.00", "100.00", "0.00", "-100.00", "0.00")
    )

    assert diagnosis.stage == FinancialStage.CRITICAL


def test_stabilization_by_low_margin() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("3000.00", "2600.00", "150.00", "250.00", "5.00")
    )

    assert diagnosis.stage == FinancialStage.STABILIZATION


def test_stabilization_by_high_debt_commitment() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("3000.00", "1000.00", "900.00", "1100.00", "30.00")
    )

    assert diagnosis.stage == FinancialStage.STABILIZATION
    assert HIGH_DEBT_COMMITMENT_PERCENTAGE == Decimal("30")


def test_control_stage() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("3000.00", "2250.00", "300.00", "450.00", "10.00")
    )

    assert diagnosis.stage == FinancialStage.CONTROL


def test_recovery_stage() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("4000.00", "2500.00", "400.00", "1100.00", "10.00")
    )

    assert diagnosis.stage == FinancialStage.RECOVERY
    assert diagnosis.label == "Recuperacao"


def test_no_debts_can_reach_recovery_with_healthy_margin() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("3000.00", "2100.00", "0.00", "900.00", "0.00")
    )

    assert diagnosis.stage == FinancialStage.RECOVERY


def test_exact_margin_low_limit_is_control_when_debt_is_not_high() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("3000.00", "2400.00", "300.00", "300.00", "10.00")
    )

    assert diagnosis.stage == FinancialStage.CONTROL
    assert LOW_MARGIN_PERCENTAGE == Decimal("10")


def test_exact_healthy_margin_and_low_debt_limit_is_recovery() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("3000.00", "1950.00", "450.00", "600.00", "15.00")
    )

    assert diagnosis.stage == FinancialStage.RECOVERY
    assert HEALTHY_MARGIN_PERCENTAGE == Decimal("20")
    assert LOW_DEBT_COMMITMENT_PERCENTAGE == Decimal("15")


def test_zero_income_without_activity_is_stabilization() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("0.00", "0.00", "0.00", "0.00", "0.00")
    )

    assert diagnosis.stage == FinancialStage.STABILIZATION


def test_negative_balance_has_priority_over_recovery_conditions() -> None:
    diagnosis = diagnose_financial_situation(
        metrics("3000.00", "3300.00", "0.00", "-300.00", "0.00")
    )

    assert diagnosis.stage == FinancialStage.CRITICAL
