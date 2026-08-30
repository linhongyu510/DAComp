import importlib.util
from pathlib import Path

MODULE_PATH = Path(__file__).parents[1] / "dacomp-de" / "evaluation_suite" / "utils.py"
SPEC = importlib.util.spec_from_file_location("de_evaluation_utils", MODULE_PATH)
assert SPEC and SPEC.loader
UTILS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(UTILS)


def make_evaluator(config=None):
    return UTILS.CSEvaluator(
        pred_dir=Path("."),
        gold_dir=Path("."),
        config=config or {},
        database_file="database.duckdb",
    )


def test_read_sql_finds_unique_nested_file(tmp_path):
    sql_file = tmp_path / "sql" / "intermediate" / "customer" / "orders.sql"
    sql_file.parent.mkdir(parents=True)
    sql_file.write_text("select 1", encoding="utf-8")

    assert make_evaluator()._read_sql(tmp_path, "intermediate", "orders") == "select 1"


def test_read_sql_prefers_flat_file(tmp_path):
    flat = tmp_path / "sql" / "intermediate" / "orders.sql"
    nested = tmp_path / "sql" / "intermediate" / "customer" / "orders.sql"
    nested.parent.mkdir(parents=True)
    flat.write_text("select 'flat'", encoding="utf-8")
    nested.write_text("select 'nested'", encoding="utf-8")

    assert (
        make_evaluator()._read_sql(tmp_path, "intermediate", "orders")
        == "select 'flat'"
    )


def test_read_sql_rejects_ambiguous_nested_files(tmp_path):
    layer_dir = tmp_path / "sql" / "intermediate"
    for domain in ("customer", "calendar"):
        sql_file = layer_dir / domain / "orders.sql"
        sql_file.parent.mkdir(parents=True)
        sql_file.write_text(f"select '{domain}'", encoding="utf-8")

    assert make_evaluator()._read_sql(tmp_path, "intermediate", "orders") == ""


def test_read_sql_honors_configured_relative_path(tmp_path):
    sql_file = tmp_path / "sql" / "intermediate" / "customer" / "orders.sql"
    sql_file.parent.mkdir(parents=True)
    sql_file.write_text("select 1", encoding="utf-8")
    config = {
        "layers": {
            "intermediate": {
                "tables": {"orders": {"sql_name": "customer/orders"}},
            }
        }
    }

    assert (
        make_evaluator(config)._read_sql(tmp_path, "intermediate", "orders")
        == "select 1"
    )
