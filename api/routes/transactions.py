from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from api.schemas.transactions import TransactionCreate, TransactionCreateResult, TransactionRead, TransactionUpdate
from api.services.csv_export_service import transactions_to_csv
from api.services.data_service import FinanceDataService, get_finance_data_service
from api.services.public_demo_guard import require_writable_demo

router = APIRouter(tags=["transactions"])


@router.get("/profiles/{profile_id}/transactions.csv")
def export_transactions_csv(
    profile_id: UUID,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> Response:
    csv_data = transactions_to_csv(service.list_transactions(profile_id))
    return Response(
        content=csv_data,
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="espanta-divida-movimentacoes.csv"'
        },
    )


@router.get("/profiles/{profile_id}/transactions", response_model=list[TransactionRead])
def list_transactions(
    profile_id: UUID,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> list[dict]:
    return service.list_transactions(profile_id)


@router.post(
    "/profiles/{profile_id}/transactions",
    response_model=TransactionCreateResult,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_writable_demo)],
)
def create_transaction(
    profile_id: UUID,
    transaction: TransactionCreate,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> dict[str, list[dict]]:
    return {"transactions": service.create_transaction(profile_id, transaction)}


@router.patch(
    "/transactions/{transaction_id}",
    response_model=TransactionRead,
    dependencies=[Depends(require_writable_demo)],
)
def update_transaction(
    transaction_id: UUID,
    transaction: TransactionUpdate,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> dict:
    return service.update_transaction(transaction_id, transaction)


@router.delete(
    "/transactions/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_writable_demo)],
)
def delete_transaction(
    transaction_id: UUID,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> Response:
    service.delete_transaction(transaction_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
