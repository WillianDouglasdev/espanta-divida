from typing import Any

DEMO_PROFILE_KEY = "espanta-divida-demo"


class DemoRepository:
    def __init__(self, client: Any) -> None:
        self.client = client

    def get_demo_profile(self) -> dict[str, Any] | None:
        response = (
            self.client.table("profiles")
            .select("*")
            .eq("demo_key", DEMO_PROFILE_KEY)
            .single()
            .execute()
        )
        return response.data

    def list_transactions(self, profile_id: str) -> list[dict[str, Any]]:
        response = (
            self.client.table("transactions")
            .select("*")
            .eq("profile_id", profile_id)
            .order("transaction_date")
            .execute()
        )
        return response.data or []

    def list_active_debts(self, profile_id: str) -> list[dict[str, Any]]:
        response = (
            self.client.table("debts")
            .select("*")
            .eq("profile_id", profile_id)
            .eq("status", "active")
            .order("due_day")
            .execute()
        )
        return response.data or []

    def get_active_savings_goal(self, profile_id: str) -> dict[str, Any] | None:
        response = (
            self.client.table("savings_goals")
            .select("*")
            .eq("profile_id", profile_id)
            .eq("status", "active")
            .maybe_single()
            .execute()
        )
        return response.data

    def get_planned_purchase_goal(self, profile_id: str) -> dict[str, Any] | None:
        response = (
            self.client.table("purchase_goals")
            .select("*")
            .eq("profile_id", profile_id)
            .eq("status", "planned")
            .maybe_single()
            .execute()
        )
        return response.data
