from fastapi import APIRouter, HTTPException, status

from api.schemas.dashboard import DemoDashboard
from api.schemas.explanation import ExplanationResponse
from api.services.ai_explanation_service import explain_dashboard
from api.services.dashboard_service import get_demo_dashboard
from api.services.demo_data import reset_demo_data
from api.services.supabase_client import is_supabase_configured

router = APIRouter(prefix="/demo", tags=["demo"])


@router.get("/dashboard", response_model=DemoDashboard)
def demo_dashboard() -> DemoDashboard:
    return get_demo_dashboard()


@router.post("/explanation", response_model=ExplanationResponse)
def demo_explanation() -> ExplanationResponse:
    return explain_dashboard(get_demo_dashboard())


@router.post("/reset", response_model=DemoDashboard)
def reset_demo_dashboard() -> DemoDashboard:
    if is_supabase_configured():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Demo reset is only available in local demo mode.",
        )
    reset_demo_data()
    return get_demo_dashboard()
