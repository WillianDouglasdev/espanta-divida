from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from api.schemas.debts import DebtCreate, DebtRead, DebtUpdate
from api.services.data_service import FinanceDataService, get_finance_data_service

router = APIRouter(tags=["debts"])


@router.get("/profiles/{profile_id}/debts", response_model=list[DebtRead])
def list_debts(
    profile_id: UUID,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> list[dict]:
    return service.list_debts(profile_id)


@router.post(
    "/profiles/{profile_id}/debts",
    response_model=DebtRead,
    status_code=status.HTTP_201_CREATED,
)
def create_debt(
    profile_id: UUID,
    debt: DebtCreate,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> dict:
    return service.create_debt(profile_id, debt)


@router.patch("/debts/{debt_id}", response_model=DebtRead)
def update_debt(
    debt_id: UUID,
    debt: DebtUpdate,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> dict:
    return service.update_debt(debt_id, debt)


@router.delete("/debts/{debt_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_debt(
    debt_id: UUID,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> Response:
    service.delete_debt(debt_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
