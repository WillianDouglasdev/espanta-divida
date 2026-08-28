from decimal import Decimal
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field

from api.schemas.common import Money


class FinancialMetrics(BaseModel):
    monthly_income: Money
    monthly_expenses: Money
    monthly_debt_payments: Money
    total_active_debt: Money
    monthly_balance: Money
    available_margin: Money
    debt_commitment_percentage: Decimal
    expense_commitment_percentage: Decimal


class FinancialStage(StrEnum):
    CRITICAL = "CRITICAL"
    STABILIZATION = "STABILIZATION"
    CONTROL = "CONTROL"
    RECOVERY = "RECOVERY"


class FinancialDiagnosis(BaseModel):
    stage: FinancialStage
    label: str
    summary: str


class InsightSeverity(StrEnum):
    INFO = "INFO"
    ATTENTION = "ATTENTION"
    ALERT = "ALERT"


class FinancialInsightType(StrEnum):
    MONTHLY_DEFICIT = "MONTHLY_DEFICIT"
    HIGH_EXPENSE_COMMITMENT = "HIGH_EXPENSE_COMMITMENT"
    HIGH_DEBT_COMMITMENT = "HIGH_DEBT_COMMITMENT"
    LOW_AVAILABLE_MARGIN = "LOW_AVAILABLE_MARGIN"
    DOMINANT_EXPENSE_CATEGORY = "DOMINANT_EXPENSE_CATEGORY"
    EXPENSE_CATEGORY_INCREASE = "EXPENSE_CATEGORY_INCREASE"
    POSITIVE_EXPENSE_TREND = "POSITIVE_EXPENSE_TREND"
    PURCHASE_GOAL_PRESSURE = "PURCHASE_GOAL_PRESSURE"


class FinancialInsight(BaseModel):
    type: FinancialInsightType
    severity: InsightSeverity
    title: str
    message: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class PurchaseProjectionStatus(StrEnum):
    NOT_RECOMMENDED = "NOT_RECOMMENDED"
    CAUTION = "CAUTION"
    VIABLE = "VIABLE"


class PurchaseProjection(BaseModel):
    name: str
    target_amount: Money
    monthly_saving: Money
    initial_target_amount: Money
    months_to_initial_target: int | None
    months_to_full_target: int | None
    estimated_initial_date: str | None
    estimated_full_date: str | None
    pressures_budget: bool
    status: PurchaseProjectionStatus
    message: str


class DebtProjection(BaseModel):
    name: str
    current_amount: Money
    monthly_payment: Money
    estimated_months: int | None
    estimated_payoff_date: str | None
    is_estimate_available: bool


class SavingsGoalProjection(BaseModel):
    name: str
    target_amount: Money
    current_amount: Money
    monthly_saving: Money
    remaining_amount: Money
    estimated_months: int | None
    estimated_completion_date: str | None
    is_estimate_available: bool
