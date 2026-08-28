from typing import Any

from api.services.demo_repository import DEMO_PROFILE_KEY, DemoRepository


class FakeResponse:
    def __init__(self, data: Any) -> None:
        self.data = data


class FakeQuery:
    def __init__(self, table_name: str, data: Any, calls: list[tuple[Any, ...]]) -> None:
        self.table_name = table_name
        self.data = data
        self.calls = calls

    def select(self, columns: str) -> "FakeQuery":
        self.calls.append((self.table_name, "select", columns))
        return self

    def eq(self, column: str, value: Any) -> "FakeQuery":
        self.calls.append((self.table_name, "eq", column, value))
        return self

    def order(self, column: str) -> "FakeQuery":
        self.calls.append((self.table_name, "order", column))
        return self

    def single(self) -> "FakeQuery":
        self.calls.append((self.table_name, "single"))
        return self

    def maybe_single(self) -> "FakeQuery":
        self.calls.append((self.table_name, "maybe_single"))
        return self

    def execute(self) -> FakeResponse:
        self.calls.append((self.table_name, "execute"))
        return FakeResponse(self.data)


class FakeClient:
    def __init__(self, data_by_table: dict[str, Any]) -> None:
        self.data_by_table = data_by_table
        self.calls: list[tuple[Any, ...]] = []

    def table(self, table_name: str) -> FakeQuery:
        self.calls.append((table_name, "table"))
        return FakeQuery(table_name, self.data_by_table.get(table_name), self.calls)


def test_repository_fetches_demo_profile_by_key() -> None:
    client = FakeClient({"profiles": {"id": "profile-id", "demo_key": DEMO_PROFILE_KEY}})
    repository = DemoRepository(client)

    profile = repository.get_demo_profile()

    assert profile == {"id": "profile-id", "demo_key": DEMO_PROFILE_KEY}
    assert ("profiles", "eq", "demo_key", DEMO_PROFILE_KEY) in client.calls
    assert ("profiles", "single") in client.calls


def test_repository_lists_transactions_for_profile() -> None:
    client = FakeClient({"transactions": [{"id": "transaction-id"}]})
    repository = DemoRepository(client)

    transactions = repository.list_transactions("profile-id")

    assert transactions == [{"id": "transaction-id"}]
    assert ("transactions", "eq", "profile_id", "profile-id") in client.calls
    assert ("transactions", "order", "transaction_date") in client.calls


def test_repository_fetches_active_goals_and_debts() -> None:
    client = FakeClient(
        {
            "debts": [{"id": "debt-id"}],
            "savings_goals": {"id": "savings-id"},
            "purchase_goals": {"id": "purchase-id"},
        }
    )
    repository = DemoRepository(client)

    assert repository.list_active_debts("profile-id") == [{"id": "debt-id"}]
    assert repository.get_active_savings_goal("profile-id") == {"id": "savings-id"}
    assert repository.get_planned_purchase_goal("profile-id") == {"id": "purchase-id"}

    assert ("debts", "eq", "status", "active") in client.calls
    assert ("savings_goals", "eq", "status", "active") in client.calls
    assert ("purchase_goals", "eq", "status", "planned") in client.calls
