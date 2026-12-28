from pathlib import Path

M = Path(__file__).resolve().parent.parent / "migrations"


def test_migration_files_exist_in_order():
    assert sorted(p.name for p in M.glob("*.sql")) == [
        "001_init.sql",
        "003_expand_name.sql",
        "004_contract_title.sql",
    ]


def test_expand_is_additive_and_contract_drops_title():
    expand = (M / "003_expand_name.sql").read_text()
    contract = (M / "004_contract_title.sql").read_text()
    assert "ADD COLUMN IF NOT EXISTS name" in expand
    assert "DROP COLUMN" not in expand
    assert "DROP COLUMN IF EXISTS title" in contract
