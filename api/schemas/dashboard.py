from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel

from api.schemas.analysis import (
    DebtProjection,
    FinancialDiagnosis,
    FinancialInsight,
    FinancialMetrics,
    PurchaseProjection,
    SavingsGoalProjection,
)
from api.schemas.common import Money


class DashboardDebt(BaseModel):
    name: str
    current_amount: Money
    monthly_payment: Money


class MonthlyHistoryPoint(BaseModel):
    month: str
    label: str
    income: Money
    expenses: Money
    balance: Money
    margin: Money


class CategorySummary(BaseModel):
    category: str
    amount: Money
    percentage: Decimal


class DiagnosisReason(BaseModel):
    title: str
    detail: str
    tone: str


class DemoDashboard(BaseModel):
    profile_id: UUID
    display_name: str
    period: str
    metrics: FinancialMetrics
    diagnosis: FinancialDiagnosis
    insights: list[FinancialInsight]
    purchase_projection: PurchaseProjection | None
    debt_projections: list[DebtProjection]
    savings_goal_projection: SavingsGoalProjection | None
    primary_risk: str | None
    featured_projection: str | None
    diagnosis_reasons: list[DiagnosisReason]
    monthly_history: list[MonthlyHistoryPoint]
    current_month_categories: list[CategorySummary]
    debts: list[DashboardDebt]
    next_step: str
