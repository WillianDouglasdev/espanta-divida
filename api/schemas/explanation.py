from enum import StrEnum

from pydantic import BaseModel, Field


class ExplanationSource(StrEnum):
    AI = "AI"
    DETERMINISTIC = "DETERMINISTIC"


class ExplanationResponse(BaseModel):
    source: ExplanationSource
    explanation: str = Field(min_length=1)
