from datetime import date, datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field, model_validator

from api.schemas.common import Category, PositiveMoney, TransactionType


class TransactionCreate(BaseModel):
    transaction_type: TransactionType
    description: Annotated[str, Field(min_length=1, max_length=160)]
    amount: PositiveMoney
    category: Category | None = None
    transaction_date: date
    recurrence_months: Annotated[int | None, Field(ge=1, le=3)] = None

    @model_validator(mode="after")
    def validate_category_and_recurrence(self) -> "TransactionCreate":
        if self.transaction_type == "expense" and self.category is None:
            raise ValueError("Expense transactions require a category.")
        if self.transaction_type == "income" and self.recurrence_months is not None:
            raise ValueError("Recurrence is only supported for expenses.")
        return self


class TransactionUpdate(BaseModel):
    transaction_type: TransactionType | None = None
    description: Annotated[str | None, Field(min_length=1, max_length=160)] = None
    amount: PositiveMoney | None = None
    category: Category | None = None
    transaction_date: date | None = None

    @model_validator(mode="after")
    def validate_expense_category(self) -> "TransactionUpdate":
        if self.transaction_type == "expense" and self.category is None:
            raise ValueError("Expense transactions require a category.")
        return self


class TransactionRead(BaseModel):
    id: UUID
    profile_id: UUID
    transaction_type: TransactionType
    description: str
    amount: PositiveMoney
    category: Category | None
    transaction_date: date
    recurrence_group_id: UUID | None = None
    recurrence_months: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class TransactionCreateResult(BaseModel):
    transactions: list[TransactionRead]
