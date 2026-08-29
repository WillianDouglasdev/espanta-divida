import calendar
from datetime import date
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from api.schemas.debts import DebtCreate, DebtUpdate
from api.schemas.goals import PurchaseGoalUpsert, SavingsGoalUpsert
from api.schemas.profiles import ProfileUpsert
from api.schemas.transactions import TransactionCreate, TransactionUpdate
from api.services.errors import DatabaseOperationError, ResourceNotFoundError
from api.services.supabase_client import get_supabase_client, is_supabase_configured

MONEY_FIELDS_BY_TABLE = {
    "profiles": {"monthly_income"},
    "transactions": {"amount"},
    "debts": {"current_amount", "monthly_payment"},
    "savings_goals": {"target_amount", "current_amount", "monthly_saving"},
    "purchase_goals": {"target_amount", "monthly_saving"},
}


class FinanceDataService:
    def __init__(self, client: Any) -> None:
        self.client = client

    def get_profile(self, profile_id: UUID) -> dict[str, Any]:
        return self._get_required("profiles", profile_id)

    def upsert_profile(self, profile_id: UUID, profile: ProfileUpsert) -> dict[str, Any]:
        payload = profile.model_dump(mode="json")
        payload["id"] = str(profile_id)
        response = self._execute(
            self.client.table("profiles").upsert(payload).select("*").single()
        )
        return self._single_result("profiles", response)

    def list_transactions(self, profile_id: UUID) -> list[dict[str, Any]]:
        response = self._execute(
            self.client.table("transactions")
            .select("*")
            .eq("profile_id", str(profile_id))
            .order("transaction_date")
        )
        return self._list_result("transactions", response)

    def create_transaction(self, profile_id: UUID, transaction: TransactionCreate) -> list[dict[str, Any]]:
        payloads = self._transaction_payloads(profile_id, transaction)
        response = self._execute(self.client.table("transactions").insert(payloads).select("*"))
        return self._list_result("transactions", response)

    def update_transaction(self, transaction_id: UUID, transaction: TransactionUpdate) -> dict[str, Any]:
        payload = transaction.model_dump(mode="json", exclude_unset=True)
        if not payload:
            return self._get_required("transactions", transaction_id)
        return self._update_by_id("transactions", transaction_id, payload)

    def delete_transaction(self, transaction_id: UUID) -> None:
        self._delete_by_id("transactions", transaction_id)

    def list_debts(self, profile_id: UUID) -> list[dict[str, Any]]:
        response = self._execute(
            self.client.table("debts")
            .select("*")
            .eq("profile_id", str(profile_id))
            .order("due_day")
        )
        return self._list_result("debts", response)

    def create_debt(self, profile_id: UUID, debt: DebtCreate) -> dict[str, Any]:
        payload = debt.model_dump(mode="json")
        payload["profile_id"] = str(profile_id)
        response = self._execute(self.client.table("debts").insert(payload).select("*").single())
        return self._single_result("debts", response)

    def update_debt(self, debt_id: UUID, debt: DebtUpdate) -> dict[str, Any]:
        payload = debt.model_dump(mode="json", exclude_unset=True)
        if not payload:
            return self._get_required("debts", debt_id)
        return self._update_by_id("debts", debt_id, payload)

    def delete_debt(self, debt_id: UUID) -> None:
        self._delete_by_id("debts", debt_id)

    def get_current_savings_goal(self, profile_id: UUID) -> dict[str, Any]:
        return self._get_current_goal("savings_goals", profile_id, "active")

    def upsert_savings_goal(self, profile_id: UUID, goal: SavingsGoalUpsert) -> dict[str, Any]:
        existing = self._find_current_goal("savings_goals", profile_id, "active")
        payload = goal.model_dump(mode="json")
        payload["profile_id"] = str(profile_id)
        if existing:
            return self._update_by_id("savings_goals", UUID(existing["id"]), payload)
        response = self._execute(self.client.table("savings_goals").insert(payload).select("*").single())
        return self._single_result("savings_goals", response)

    def delete_current_savings_goal(self, profile_id: UUID) -> None:
        goal = self._get_current_goal("savings_goals", profile_id, "active")
        self._delete_by_id("savings_goals", UUID(goal["id"]))

    def get_planned_purchase_goal(self, profile_id: UUID) -> dict[str, Any]:
        return self._get_current_goal("purchase_goals", profile_id, "planned")

    def upsert_purchase_goal(self, profile_id: UUID, goal: PurchaseGoalUpsert) -> dict[str, Any]:
        existing = self._find_current_goal("purchase_goals", profile_id, "planned")
        payload = goal.model_dump(mode="json")
        payload["profile_id"] = str(profile_id)
        if existing:
            return self._update_by_id("purchase_goals", UUID(existing["id"]), payload)
        response = self._execute(self.client.table("purchase_goals").insert(payload).select("*").single())
        return self._single_result("purchase_goals", response)

    def delete_planned_purchase_goal(self, profile_id: UUID) -> None:
        goal = self._get_current_goal("purchase_goals", profile_id, "planned")
        self._delete_by_id("purchase_goals", UUID(goal["id"]))

    def _get_required(self, table_name: str, item_id: UUID) -> dict[str, Any]:
        response = self._execute(
            self.client.table(table_name).select("*").eq("id", str(item_id)).maybe_single()
        )
        result = response.data
        if not result:
            raise ResourceNotFoundError(f"{table_name} not found.")
        return self._normalize_supabase_record(table_name, result)

    def _get_current_goal(self, table_name: str, profile_id: UUID, status: str) -> dict[str, Any]:
        result = self._find_current_goal(table_name, profile_id, status)
        if not result:
            raise ResourceNotFoundError(f"{table_name} not found.")
        return result

    def _find_current_goal(
        self,
        table_name: str,
        profile_id: UUID,
        status: str,
    ) -> dict[str, Any] | None:
        response = self._execute(
            self.client.table(table_name)
            .select("*")
            .eq("profile_id", str(profile_id))
            .eq("status", status)
            .maybe_single()
        )
        if not response.data:
            return None
        return self._normalize_supabase_record(table_name, response.data)

    def _update_by_id(self, table_name: str, item_id: UUID, payload: dict[str, Any]) -> dict[str, Any]:
        response = self._execute(
            self.client.table(table_name)
            .update(payload)
            .eq("id", str(item_id))
            .select("*")
            .maybe_single()
        )
        if not response.data:
            raise ResourceNotFoundError(f"{table_name} not found.")
        return self._normalize_supabase_record(table_name, response.data)

    def _delete_by_id(self, table_name: str, item_id: UUID) -> None:
        self._get_required(table_name, item_id)
        self._execute(self.client.table(table_name).delete().eq("id", str(item_id)))

    def _transaction_payloads(
        self,
        profile_id: UUID,
        transaction: TransactionCreate,
    ) -> list[dict[str, Any]]:
        recurrence_months = transaction.recurrence_months or 1
        recurrence_group_id = str(uuid4()) if recurrence_months > 1 else None
        payloads = []

        for month_offset in range(recurrence_months):
            payload = transaction.model_dump(mode="json", exclude={"recurrence_months"})
            payload["profile_id"] = str(profile_id)
            payload["transaction_date"] = self._add_months(
                transaction.transaction_date,
                month_offset,
            ).isoformat()
            if recurrence_group_id:
                payload["recurrence_group_id"] = recurrence_group_id
                payload["recurrence_months"] = recurrence_months
            payloads.append(payload)

        return payloads

    @staticmethod
    def _add_months(original_date: date, month_offset: int) -> date:
        month_index = original_date.month - 1 + month_offset
        year = original_date.year + month_index // 12
        month = month_index % 12 + 1
        day = min(original_date.day, calendar.monthrange(year, month)[1])
        return date(year, month, day)

    @classmethod
    def _list_result(cls, table_name: str, response: Any) -> list[dict[str, Any]]:
        return [
            cls._normalize_supabase_record(table_name, item)
            for item in response.data or []
        ]

    @classmethod
    def _single_result(cls, table_name: str, response: Any) -> dict[str, Any]:
        data = response.data
        if isinstance(data, list):
            if not data:
                raise ResourceNotFoundError("Resource not found.")
            return cls._normalize_supabase_record(table_name, data[0])
        if not data:
            raise ResourceNotFoundError("Resource not found.")
        return cls._normalize_supabase_record(table_name, data)

    @staticmethod
    def _normalize_supabase_record(table_name: str, record: dict[str, Any]) -> dict[str, Any]:
        money_fields = MONEY_FIELDS_BY_TABLE.get(table_name, set())
        normalized = dict(record)

        for field_name in money_fields:
            value = normalized.get(field_name)
            if value is not None and not isinstance(value, Decimal):
                normalized[field_name] = Decimal(str(value))

        return normalized

    @staticmethod
    def _execute(query: Any) -> Any:
        try:
            return query.execute()
        except ResourceNotFoundError:
            raise
        except Exception as exc:
            raise DatabaseOperationError("Database operation failed.") from exc


def get_finance_data_service() -> FinanceDataService:
    if not is_supabase_configured():
        from api.services.demo_data import get_demo_finance_data_service

        return get_demo_finance_data_service()
    return FinanceDataService(get_supabase_client())
