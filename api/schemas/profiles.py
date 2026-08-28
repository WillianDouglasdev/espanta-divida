from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field

from api.schemas.common import NonNegativeMoney


class ProfileUpsert(BaseModel):
    display_name: Annotated[str, Field(min_length=1, max_length=120)]
    monthly_income: NonNegativeMoney
    notes: Annotated[str | None, Field(max_length=500)] = None
    demo_key: Annotated[str | None, Field(max_length=80)] = None


class ProfileRead(ProfileUpsert):
    id: UUID
    created_at: datetime | None = None
    updated_at: datetime | None = None
