import calendar
from copy import deepcopy
from datetime import date
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from api.schemas.debts import DebtCreate, DebtUpdate
from api.schemas.goals import PurchaseGoalUpsert, SavingsGoalUpsert
from api.schemas.profiles import ProfileUpsert
from api.schemas.transactions import TransactionCreate, TransactionUpdate
from api.services.errors import ResourceNotFoundError

DEMO_PROFILE_ID = UUID("11111111-1111-4111-8111-111111111111")

INITIAL_DEMO_PROFILE = {
    "id": str(DEMO_PROFILE_ID),
    "demo_key": "espanta-divida-demo",
    "display_name": "Perfil demonstrativo",
    "monthly_income": Decimal("4200.00"),
    "notes": "Dados ficticios para demonstracao do MVP.",
}

INITIAL_DEMO_TRANSACTIONS = [
    {"id": "20000000-0000-4000-8000-000000000001", "transaction_type": "income", "description": "Salario mensal", "amount": Decimal("4200.00"), "transaction_date": date(2026, 3, 5), "category": None},
    {"id": "20000000-0000-4000-8000-000000000002", "transaction_type": "expense", "description": "Aluguel", "amount": Decimal("1450.00"), "transaction_date": date(2026, 3, 6), "category": "Moradia"},
    {"id": "20000000-0000-4000-8000-000000000003", "transaction_type": "expense", "description": "Mercado", "amount": Decimal("850.00"), "transaction_date": date(2026, 3, 10), "category": "Alimentacao"},
    {"id": "20000000-0000-4000-8000-000000000004", "transaction_type": "expense", "description": "Transporte publico e aplicativo", "amount": Decimal("420.00"), "transaction_date": date(2026, 3, 15), "category": "Transporte"},
    {"id": "20000000-0000-4000-8000-000000000005", "transaction_type": "expense", "description": "Medicamentos", "amount": Decimal("260.00"), "transaction_date": date(2026, 3, 20), "category": "Saude"},
    {"id": "20000000-0000-4000-8000-000000000006", "transaction_type": "expense", "description": "Lazer familiar", "amount": Decimal("220.00"), "transaction_date": date(2026, 3, 25), "category": "Lazer"},
    {"id": "20000000-0000-4000-8000-000000000007", "transaction_type": "income", "description": "Salario mensal", "amount": Decimal("4200.00"), "transaction_date": date(2026, 4, 5), "category": None},
    {"id": "20000000-0000-4000-8000-000000000008", "transaction_type": "income", "description": "Freelance pontual", "amount": Decimal("450.00"), "transaction_date": date(2026, 4, 12), "category": None},
    {"id": "20000000-0000-4000-8000-000000000009", "transaction_type": "expense", "description": "Aluguel", "amount": Decimal("1450.00"), "transaction_date": date(2026, 4, 6), "category": "Moradia"},
    {"id": "20000000-0000-4000-8000-000000000010", "transaction_type": "expense", "description": "Mercado", "amount": Decimal("780.00"), "transaction_date": date(2026, 4, 10), "category": "Alimentacao"},
    {"id": "20000000-0000-4000-8000-000000000011", "transaction_type": "expense", "description": "Curso online", "amount": Decimal("180.00"), "transaction_date": date(2026, 4, 18), "category": "Educacao"},
    {"id": "20000000-0000-4000-8000-000000000012", "transaction_type": "expense", "description": "Transporte", "amount": Decimal("390.00"), "transaction_date": date(2026, 4, 21), "category": "Transporte"},
    {"id": "20000000-0000-4000-8000-000000000013", "transaction_type": "income", "description": "Salario mensal", "amount": Decimal("4200.00"), "transaction_date": date(2026, 5, 5), "category": None},
    {"id": "20000000-0000-4000-8000-000000000014", "transaction_type": "expense", "description": "Aluguel", "amount": Decimal("1450.00"), "transaction_date": date(2026, 5, 6), "category": "Moradia"},
    {"id": "20000000-0000-4000-8000-000000000015", "transaction_type": "expense", "description": "Mercado", "amount": Decimal("920.00"), "transaction_date": date(2026, 5, 11), "category": "Alimentacao"},
    {"id": "20000000-0000-4000-8000-000000000016", "transaction_type": "expense", "description": "Consulta medica", "amount": Decimal("540.00"), "transaction_date": date(2026, 5, 14), "category": "Saude"},
    {"id": "20000000-0000-4000-8000-000000000017", "transaction_type": "expense", "description": "Transporte", "amount": Decimal("410.00"), "transaction_date": date(2026, 5, 20), "category": "Transporte"},
    {"id": "20000000-0000-4000-8000-000000000018", "transaction_type": "expense", "description": "Assinaturas digitais", "amount": Decimal("95.00"), "transaction_date": date(2026, 5, 22), "category": "Assinaturas"},
    {"id": "20000000-0000-4000-8000-000000000019", "transaction_type": "income", "description": "Salario mensal", "amount": Decimal("4200.00"), "transaction_date": date(2026, 6, 5), "category": None},
    {"id": "20000000-0000-4000-8000-000000000020", "transaction_type": "expense", "description": "Aluguel", "amount": Decimal("1450.00"), "transaction_date": date(2026, 6, 6), "category": "Moradia"},
    {"id": "20000000-0000-4000-8000-000000000021", "transaction_type": "expense", "description": "Mercado", "amount": Decimal("980.00"), "transaction_date": date(2026, 6, 10), "category": "Alimentacao"},
    {"id": "20000000-0000-4000-8000-000000000022", "transaction_type": "expense", "description": "Transporte", "amount": Decimal("450.00"), "transaction_date": date(2026, 6, 16), "category": "Transporte"},
    {"id": "20000000-0000-4000-8000-000000000023", "transaction_type": "expense", "description": "Streaming familiar", "amount": Decimal("39.90"), "transaction_date": date(2026, 6, 20), "category": "Assinaturas", "recurrence_group_id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa", "recurrence_months": 3},
    {"id": "20000000-0000-4000-8000-000000000024", "transaction_type": "expense", "description": "Manutencao emergencial", "amount": Decimal("680.00"), "transaction_date": date(2026, 6, 24), "category": "Outros"},
    {"id": "20000000-0000-4000-8000-000000000025", "transaction_type": "income", "description": "Salario mensal", "amount": Decimal("4200.00"), "transaction_date": date(2026, 7, 5), "category": None},
    {"id": "20000000-0000-4000-8000-000000000026", "transaction_type": "expense", "description": "Aluguel", "amount": Decimal("1450.00"), "transaction_date": date(2026, 7, 6), "category": "Moradia"},
    {"id": "20000000-0000-4000-8000-000000000027", "transaction_type": "expense", "description": "Mercado", "amount": Decimal("760.00"), "transaction_date": date(2026, 7, 10), "category": "Alimentacao"},
    {"id": "20000000-0000-4000-8000-000000000028", "transaction_type": "expense", "description": "Transporte", "amount": Decimal("360.00"), "transaction_date": date(2026, 7, 15), "category": "Transporte"},
    {"id": "20000000-0000-4000-8000-000000000029", "transaction_type": "expense", "description": "Streaming familiar", "amount": Decimal("39.90"), "transaction_date": date(2026, 7, 20), "category": "Assinaturas", "recurrence_group_id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa", "recurrence_months": 3},
    {"id": "20000000-0000-4000-8000-000000000030", "transaction_type": "expense", "description": "Reserva para meta", "amount": Decimal("250.00"), "transaction_date": date(2026, 7, 28), "category": "Outros"},
    {"id": "20000000-0000-4000-8000-000000000031", "transaction_type": "income", "description": "Salario mensal", "amount": Decimal("4200.00"), "transaction_date": date(2026, 8, 5), "category": None},
    {"id": "20000000-0000-4000-8000-000000000032", "transaction_type": "expense", "description": "Aluguel", "amount": Decimal("1450.00"), "transaction_date": date(2026, 8, 6), "category": "Moradia"},
    {"id": "20000000-0000-4000-8000-000000000033", "transaction_type": "expense", "description": "Mercado", "amount": Decimal("720.00"), "transaction_date": date(2026, 8, 10), "category": "Alimentacao"},
    {"id": "20000000-0000-4000-8000-000000000034", "transaction_type": "expense", "description": "Transporte", "amount": Decimal("340.00"), "transaction_date": date(2026, 8, 15), "category": "Transporte"},
    {"id": "20000000-0000-4000-8000-000000000035", "transaction_type": "expense", "description": "Streaming familiar", "amount": Decimal("39.90"), "transaction_date": date(2026, 8, 20), "category": "Assinaturas", "recurrence_group_id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa", "recurrence_months": 3},
    {"id": "20000000-0000-4000-8000-000000000036", "transaction_type": "expense", "description": "Lazer reduzido", "amount": Decimal("120.00"), "transaction_date": date(2026, 8, 24), "category": "Lazer"},
]

INITIAL_DEMO_DEBTS = [
    {"id": "30000000-0000-4000-8000-000000000001", "name": "Cartao de credito", "current_amount": Decimal("5200.00"), "monthly_payment": Decimal("650.00"), "due_day": 12, "status": "active"},
    {"id": "30000000-0000-4000-8000-000000000002", "name": "Emprestimo pessoal", "current_amount": Decimal("3200.00"), "monthly_payment": Decimal("400.00"), "due_day": 18, "status": "active"},
    {"id": "30000000-0000-4000-8000-000000000003", "name": "Parcelamento de loja", "current_amount": Decimal("900.00"), "monthly_payment": Decimal("150.00"), "due_day": 25, "status": "active"},
]

INITIAL_DEMO_SAVINGS_GOAL = {
    "id": "40000000-0000-4000-8000-000000000001",
    "name": "Reserva inicial",
    "target_amount": Decimal("1500.00"),
    "current_amount": Decimal("500.00"),
    "monthly_saving": Decimal("250.00"),
    "status": "active",
}

INITIAL_DEMO_PURCHASE_GOAL = {
    "id": "50000000-0000-4000-8000-000000000001",
    "name": "Notebook para estudos",
    "target_amount": Decimal("3200.00"),
    "monthly_saving": Decimal("300.00"),
    "status": "planned",
}


class DemoFinanceDataService:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.profile = deepcopy(INITIAL_DEMO_PROFILE)
        self.transactions = {
            item["id"]: self._with_profile(item)
            for item in deepcopy(INITIAL_DEMO_TRANSACTIONS)
        }
        self.debts = {
            item["id"]: self._with_profile(item)
            for item in deepcopy(INITIAL_DEMO_DEBTS)
        }
        self.savings_goal = self._with_profile(deepcopy(INITIAL_DEMO_SAVINGS_GOAL))
        self.purchase_goal = self._with_profile(deepcopy(INITIAL_DEMO_PURCHASE_GOAL))

    def get_profile(self, profile_id: UUID) -> dict[str, Any]:
        self._ensure_demo_profile(profile_id)
        return deepcopy(self.profile)

    def upsert_profile(self, profile_id: UUID, profile: ProfileUpsert) -> dict[str, Any]:
        self._ensure_demo_profile(profile_id)
        payload = profile.model_dump(mode="json")
        payload["id"] = str(profile_id)
        self.profile = payload
        return deepcopy(self.profile)

    def list_transactions(self, profile_id: UUID) -> list[dict[str, Any]]:
        self._ensure_demo_profile(profile_id)
        return sorted(
            deepcopy(list(self.transactions.values())),
            key=lambda item: item["transaction_date"],
        )

    def create_transaction(self, profile_id: UUID, transaction: TransactionCreate) -> list[dict[str, Any]]:
        self._ensure_demo_profile(profile_id)
        created = []
        for payload in self._transaction_payloads(profile_id, transaction):
            self.transactions[payload["id"]] = payload
            created.append(deepcopy(payload))
        return created

    def update_transaction(self, transaction_id: UUID, transaction: TransactionUpdate) -> dict[str, Any]:
        item = self._get_required(self.transactions, transaction_id)
        payload = transaction.model_dump(mode="json", exclude_unset=True)
        item.update(payload)
        return deepcopy(item)

    def delete_transaction(self, transaction_id: UUID) -> None:
        self._delete_required(self.transactions, transaction_id)

    def list_debts(self, profile_id: UUID) -> list[dict[str, Any]]:
        self._ensure_demo_profile(profile_id)
        return sorted(deepcopy(list(self.debts.values())), key=lambda item: item["due_day"])

    def create_debt(self, profile_id: UUID, debt: DebtCreate) -> dict[str, Any]:
        self._ensure_demo_profile(profile_id)
        payload = debt.model_dump(mode="json")
        payload["id"] = str(uuid4())
        payload["profile_id"] = str(profile_id)
        self.debts[payload["id"]] = payload
        return deepcopy(payload)

    def update_debt(self, debt_id: UUID, debt: DebtUpdate) -> dict[str, Any]:
        item = self._get_required(self.debts, debt_id)
        item.update(debt.model_dump(mode="json", exclude_unset=True))
        return deepcopy(item)

    def delete_debt(self, debt_id: UUID) -> None:
        self._delete_required(self.debts, debt_id)

    def get_current_savings_goal(self, profile_id: UUID) -> dict[str, Any]:
        self._ensure_demo_profile(profile_id)
        if not self.savings_goal or self.savings_goal.get("status") != "active":
            raise ResourceNotFoundError("savings goal not found.")
        return deepcopy(self.savings_goal)

    def upsert_savings_goal(self, profile_id: UUID, goal: SavingsGoalUpsert) -> dict[str, Any]:
        self._ensure_demo_profile(profile_id)
        payload = goal.model_dump(mode="json")
        payload["id"] = self.savings_goal["id"] if self.savings_goal else str(uuid4())
        payload["profile_id"] = str(profile_id)
        self.savings_goal = payload
        return deepcopy(payload)

    def delete_current_savings_goal(self, profile_id: UUID) -> None:
        self.get_current_savings_goal(profile_id)
        self.savings_goal = None

    def get_planned_purchase_goal(self, profile_id: UUID) -> dict[str, Any]:
        self._ensure_demo_profile(profile_id)
        if not self.purchase_goal or self.purchase_goal.get("status") != "planned":
            raise ResourceNotFoundError("purchase goal not found.")
        return deepcopy(self.purchase_goal)

    def upsert_purchase_goal(self, profile_id: UUID, goal: PurchaseGoalUpsert) -> dict[str, Any]:
        self._ensure_demo_profile(profile_id)
        payload = goal.model_dump(mode="json")
        payload["id"] = self.purchase_goal["id"] if self.purchase_goal else str(uuid4())
        payload["profile_id"] = str(profile_id)
        self.purchase_goal = payload
        return deepcopy(payload)

    def delete_planned_purchase_goal(self, profile_id: UUID) -> None:
        self.get_planned_purchase_goal(profile_id)
        self.purchase_goal = None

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
            payload["id"] = str(uuid4())
            payload["profile_id"] = str(profile_id)
            payload["transaction_date"] = self._add_months(transaction.transaction_date, month_offset)
            payload["recurrence_group_id"] = recurrence_group_id
            payload["recurrence_months"] = recurrence_months if recurrence_group_id else None
            payloads.append(payload)

        return payloads

    def _ensure_demo_profile(self, profile_id: UUID) -> None:
        if profile_id != DEMO_PROFILE_ID:
            raise ResourceNotFoundError("profile not found.")

    @staticmethod
    def _with_profile(item: dict[str, Any]) -> dict[str, Any]:
        item["profile_id"] = str(DEMO_PROFILE_ID)
        item.setdefault("recurrence_group_id", None)
        item.setdefault("recurrence_months", None)
        return item

    @staticmethod
    def _get_required(items: dict[str, dict[str, Any]], item_id: UUID) -> dict[str, Any]:
        item = items.get(str(item_id))
        if not item:
            raise ResourceNotFoundError("resource not found.")
        return item

    @staticmethod
    def _delete_required(items: dict[str, dict[str, Any]], item_id: UUID) -> None:
        item = str(item_id)
        if item not in items:
            raise ResourceNotFoundError("resource not found.")
        del items[item]

    @staticmethod
    def _add_months(original_date: date, month_offset: int) -> date:
        month_index = original_date.month - 1 + month_offset
        year = original_date.year + month_index // 12
        month = month_index % 12 + 1
        day = min(original_date.day, calendar.monthrange(year, month)[1])
        return date(year, month, day)


_demo_service = DemoFinanceDataService()


def get_demo_finance_data_service() -> DemoFinanceDataService:
    return _demo_service


def reset_demo_data() -> DemoFinanceDataService:
    _demo_service.reset()
    return _demo_service
