from uuid import UUID

from fastapi import APIRouter, Depends

from api.schemas.profiles import ProfileRead, ProfileUpsert
from api.services.data_service import FinanceDataService, get_finance_data_service
from api.services.public_demo_guard import require_writable_demo

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get("/{profile_id}", response_model=ProfileRead)
def get_profile(
    profile_id: UUID,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> dict:
    return service.get_profile(profile_id)


@router.put(
    "/{profile_id}",
    response_model=ProfileRead,
    dependencies=[Depends(require_writable_demo)],
)
def upsert_profile(
    profile_id: UUID,
    profile: ProfileUpsert,
    service: FinanceDataService = Depends(get_finance_data_service),
) -> dict:
    return service.upsert_profile(profile_id, profile)
