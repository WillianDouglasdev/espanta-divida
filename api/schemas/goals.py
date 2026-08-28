from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field, model_validator

from api.schemas.common import (
    NonNegativeMoney,
    PositiveMoney,
    PurchaseGoalStatus,
    SavingsGoalStatus,
)


class SavingsGoalUpsert(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=160)]
    target_amount: PositiveMoney
    current_amount: NonNegativeMoney = 0
    monthly_saving: NonNegativeMoney = 0
    status: SavingsGoalStatus = "active"

    @model_validator(mode="after")
    def validate_progress(self) -> "SavingsGoalUpsert":
        if self.current_amount > self.target_amount:
            raise ValueError("Current amount cannot exceed target amount.")
        return self


class SavingsGoalRead(SavingsGoalUpsert):
    id: UUID
    profile_id: UUID
    created_at: datetime | None = None
    updated_at: datetime | None = None


class PurchaseGoalUpsert(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=160)]
    target_amount: PositiveMoney
    monthly_saving: PositiveMoney
    status: PurchaseGoalStatus = "planned"


class PurchaseGoalRead(PurchaseGoalUpsert):
    id: UUID
    profile_id: UUID
    created_at: datetime | None = None
    updated_at: datetime | None = None
