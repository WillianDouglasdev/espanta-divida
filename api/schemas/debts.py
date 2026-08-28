from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field

from api.schemas.common import DebtStatus, NonNegativeMoney


class DebtCreate(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=160)]
    current_amount: NonNegativeMoney
    monthly_payment: NonNegativeMoney
    due_day: Annotated[int, Field(ge=1, le=31)]
    status: DebtStatus = "active"


class DebtUpdate(BaseModel):
    name: Annotated[str | None, Field(min_length=1, max_length=160)] = None
    current_amount: NonNegativeMoney | None = None
    monthly_payment: NonNegativeMoney | None = None
    due_day: Annotated[int | None, Field(ge=1, le=31)] = None
    status: DebtStatus | None = None


class DebtRead(BaseModel):
    id: UUID
    profile_id: UUID
    name: str
    current_amount: NonNegativeMoney
    monthly_payment: NonNegativeMoney
    due_day: int
    status: DebtStatus
    created_at: datetime | None = None
    updated_at: datetime | None = None
