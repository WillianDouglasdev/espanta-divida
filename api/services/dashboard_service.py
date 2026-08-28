from datetime import date
from typing import Any
from uuid import UUID

from api.analytics.diagnosis_reasons import build_diagnosis_reasons, select_primary_risk
from api.analytics.financial_diagnosis import diagnose_financial_situation
from api.analytics.financial_history import build_current_month_categories, build_monthly_history
from api.analytics.financial_insights import generate_financial_insights
from api.analytics.financial_metrics import calculate_financial_metrics
from api.analytics.financial_projections import (
    calculate_debt_projections,
    calculate_purchase_projection,
    calculate_savings_goal_projection,
)
from api.schemas.analysis import FinancialStage
from api.schemas.dashboard import DemoDashboard
from api.services.data_service import FinanceDataService, get_finance_data_service
from api.services.demo_data import DEMO_PROFILE_ID, get_demo_finance_data_service
from api.services.errors import ResourceNotFoundError
from api.services.supabase_client import is_supabase_configured

NEXT_STEP_BY_STAGE = {
    FinancialStage.CRITICAL: "Primeiro, precisamos fazer suas despesas caberem dentro da sua renda.",
    FinancialStage.STABILIZATION: "Seu orcamento ja esta positivo. Agora o objetivo e aumentar sua margem.",
    FinancialStage.CONTROL: "Voce ja possui maior equilibrio. Continue reduzindo dividas e construindo reserva.",
    FinancialStage.RECOVERY: "Voce ja possui uma margem mais confortavel para avancar em seus objetivos.",
}


def get_demo_dashboard() -> DemoDashboard:
    if is_supabase_configured():
        service = get_finance_data_service()
        profile = service.get_profile(DEMO_PROFILE_ID)
        transactions = service.list_transactions(DEMO_PROFILE_ID)
        debts = service.list_debts(DEMO_PROFILE_ID)
        purchase_goal = _optional_current_purchase_goal(service, DEMO_PROFILE_ID)
        savings_goal = _optional_current_savings_goal(service, DEMO_PROFILE_ID)
        return build_dashboard(profile, transactions, debts, purchase_goal, savings_goal)

    service = get_demo_finance_data_service()
    profile = service.get_profile(DEMO_PROFILE_ID)
    transactions = service.list_transactions(DEMO_PROFILE_ID)
    debts = service.list_debts(DEMO_PROFILE_ID)
    purchase_goal = _optional_current_purchase_goal(service, DEMO_PROFILE_ID)
    savings_goal = _optional_current_savings_goal(service, DEMO_PROFILE_ID)
    return build_dashboard(profile, transactions, debts, purchase_goal, savings_goal)


def build_dashboard(
    profile: dict[str, Any],
    transactions: list[dict[str, Any]],
    debts: list[dict[str, Any]],
    purchase_goal: dict[str, Any] | None = None,
    savings_goal: dict[str, Any] | None = None,
) -> DemoDashboard:
    period = _latest_period(transactions)
    reference_date = _latest_date(transactions)
    monthly_transactions = [
        transaction
        for transaction in transactions
        if _period_from_date(transaction["transaction_date"]) == period
    ]
    active_debts = [debt for debt in debts if debt.get("status") == "active"]
    metrics = calculate_financial_metrics(monthly_transactions, debts)
    diagnosis = diagnose_financial_situation(metrics)
    insights = generate_financial_insights(metrics, transactions, purchase_goal)
    purchase_projection = calculate_purchase_projection(
        purchase_goal,
        metrics,
        diagnosis,
        reference_date,
    )
    debt_projections = calculate_debt_projections(active_debts, reference_date)
    savings_goal_projection = calculate_savings_goal_projection(savings_goal, reference_date)
    monthly_history = build_monthly_history(transactions, debts)
    current_month_categories = build_current_month_categories(transactions, period)
    primary_risk = select_primary_risk(insights)
    diagnosis_reasons = build_diagnosis_reasons(metrics, insights, current_month_categories)

    return DemoDashboard(
        profile_id=UUID(str(profile["id"])),
        display_name=profile["display_name"],
        period=period,
        metrics=metrics,
        diagnosis=diagnosis,
        insights=insights,
        purchase_projection=purchase_projection,
        debt_projections=debt_projections,
        savings_goal_projection=savings_goal_projection,
        primary_risk=primary_risk,
        featured_projection=_featured_projection(savings_goal_projection, purchase_projection),
        diagnosis_reasons=diagnosis_reasons,
        monthly_history=monthly_history,
        current_month_categories=current_month_categories,
        debts=active_debts,
        next_step=NEXT_STEP_BY_STAGE[diagnosis.stage],
    )


def _optional_current_purchase_goal(
    service: FinanceDataService,
    profile_id: UUID,
) -> dict[str, Any] | None:
    try:
        return service.get_planned_purchase_goal(profile_id)
    except ResourceNotFoundError:
        return None


def _optional_current_savings_goal(
    service: FinanceDataService,
    profile_id: UUID,
) -> dict[str, Any] | None:
    try:
        return service.get_current_savings_goal(profile_id)
    except ResourceNotFoundError:
        return None


def _featured_projection(
    savings_goal_projection: Any,
    purchase_projection: Any,
) -> str | None:
    if savings_goal_projection and savings_goal_projection.is_estimate_available:
        return f"{savings_goal_projection.name} em aproximadamente {savings_goal_projection.estimated_months} meses"
    if purchase_projection and purchase_projection.months_to_initial_target is not None:
        return f"{purchase_projection.name}: 40% em aproximadamente {purchase_projection.months_to_initial_target} meses"
    return None


def _latest_period(transactions: list[dict[str, Any]]) -> str:
    return _latest_date(transactions).strftime("%Y-%m")


def _latest_date(transactions: list[dict[str, Any]]) -> date:
    if not transactions:
        return date.today()
    return max(_as_date(transaction["transaction_date"]) for transaction in transactions)


def _period_from_date(value: Any) -> str:
    return _as_date(value).strftime("%Y-%m")


def _as_date(value: Any) -> date:
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))
