from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_SQL = (ROOT / "supabase" / "schema.sql").read_text(encoding="utf-8")
SEED_SQL = (ROOT / "supabase" / "seed.sql").read_text(encoding="utf-8")


def test_schema_contains_only_mvp_tables() -> None:
    expected_tables = {
        "profiles",
        "transactions",
        "debts",
        "savings_goals",
        "purchase_goals",
    }

    for table in expected_tables:
        assert f"create table if not exists public.{table}" in SCHEMA_SQL

    assert "recurring" not in SCHEMA_SQL.lower()
    assert "ai_" not in SCHEMA_SQL.lower()
    assert "insights" not in SCHEMA_SQL.lower()


def test_schema_uses_numeric_money_fields_and_foreign_keys() -> None:
    assert "numeric(12, 2)" in SCHEMA_SQL
    assert "references public.profiles(id) on delete cascade" in SCHEMA_SQL
    assert "check (amount > 0)" in SCHEMA_SQL
    assert "transaction_type in ('income', 'expense')" in SCHEMA_SQL
    assert "recurrence_months between 1 and 3" in SCHEMA_SQL


def test_seed_is_deterministic_and_reseedable() -> None:
    assert "delete from public.profiles" in SEED_SQL
    assert "11111111-1111-4111-8111-111111111111" in SEED_SQL
    assert "espanta-divida-demo" in SEED_SQL
    assert "current_date" not in SEED_SQL.lower()
    assert "now()" not in SEED_SQL.lower()


def test_seed_has_expected_demo_coverage() -> None:
    for month in ("2026-03", "2026-04", "2026-05", "2026-06", "2026-07", "2026-08"):
        assert month in SEED_SQL

    for category in (
        "Alimentacao",
        "Transporte",
        "Moradia",
        "Saude",
        "Educacao",
        "Lazer",
        "Assinaturas",
        "Outros",
    ):
        assert category in SEED_SQL

    assert SEED_SQL.count("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa") == 3
    assert "insert into public.debts" in SEED_SQL
    assert "insert into public.savings_goals" in SEED_SQL
    assert "insert into public.purchase_goals" in SEED_SQL
