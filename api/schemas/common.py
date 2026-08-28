from decimal import Decimal
from typing import Annotated, Literal

from pydantic import Field

Money = Annotated[Decimal, Field(max_digits=12, decimal_places=2)]
PositiveMoney = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]
NonNegativeMoney = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=2)]

Category = Literal[
    "Alimentacao",
    "Transporte",
    "Moradia",
    "Saude",
    "Educacao",
    "Lazer",
    "Assinaturas",
    "Outros",
]

TransactionType = Literal["income", "expense"]
DebtStatus = Literal["active", "paused", "paid"]
SavingsGoalStatus = Literal["active", "completed", "paused"]
PurchaseGoalStatus = Literal["planned", "paused", "completed"]
