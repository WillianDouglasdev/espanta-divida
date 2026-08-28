from __future__ import annotations

import csv
from datetime import date
from decimal import Decimal
from io import StringIO
from typing import Any, Mapping, Sequence

CSV_HEADERS = ["data", "tipo", "descricao", "categoria", "valor"]


def transactions_to_csv(transactions: Sequence[Mapping[str, Any]]) -> str:
    output = StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(CSV_HEADERS)

    for transaction in transactions:
        writer.writerow(
            [
                _format_date(transaction["transaction_date"]),
                _format_transaction_type(transaction["transaction_type"]),
                transaction.get("description", ""),
                transaction.get("category") or "",
                _format_money(transaction["amount"]),
            ]
        )

    return output.getvalue()


def _format_date(value: Any) -> str:
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def _format_transaction_type(value: Any) -> str:
    if value == "income":
        return "Receita"
    if value == "expense":
        return "Despesa"
    return str(value)


def _format_money(value: Any) -> str:
    if isinstance(value, Decimal):
        amount = value
    else:
        amount = Decimal(str(value))

    return format(amount.quantize(Decimal("0.01")), "f")
