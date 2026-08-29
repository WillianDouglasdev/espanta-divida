from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from api.schemas.goals import (
    PurchaseGoalRead,
    PurchaseGoalUpsert,
    SavingsGoalRead,
    SavingsGoalUpsert,
)
from api.services.data_service import FinanceDataService, get_finance_data_service
from api.services.public_demo_guard import require_writable_demo

router = APIRouter(tags=["goals"])


@router.get("/profiles/{profile_id}/savings-goal", response_model=SavingsGoalRead)
def get_current_savings_goal(
    profile_id: UUID,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> dict:
    return service.get_current_savings_goal(profile_id)


@router.put(
    "/profiles/{profile_id}/savings-goal",
    response_model=SavingsGoalRead,
    dependencies=[Depends(require_writable_demo)],
)
def upsert_savings_goal(
    profile_id: UUID,
    goal: SavingsGoalUpsert,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> dict:
    return service.upsert_savings_goal(profile_id, goal)


@router.delete(
    "/profiles/{profile_id}/savings-goal",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_writable_demo)],
)
def delete_current_savings_goal(
    profile_id: UUID,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> Response:
    service.delete_current_savings_goal(profile_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/profiles/{profile_id}/purchase-goal", response_model=PurchaseGoalRead)
def get_planned_purchase_goal(
    profile_id: UUID,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> dict:
    return service.get_planned_purchase_goal(profile_id)


@router.put(
    "/profiles/{profile_id}/purchase-goal",
    response_model=PurchaseGoalRead,
    dependencies=[Depends(require_writable_demo)],
)
def upsert_purchase_goal(
    profile_id: UUID,
    goal: PurchaseGoalUpsert,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> dict:
    return service.upsert_purchase_goal(profile_id, goal)


@router.delete(
    "/profiles/{profile_id}/purchase-goal",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_writable_demo)],
)
def delete_planned_purchase_goal(
    profile_id: UUID,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> Response:
    service.delete_planned_purchase_goal(profile_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
