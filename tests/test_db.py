import psycopg
import pytest

from app.db import connect, migrate

def table_exists(name: str) -> bool:
    with connect() as conn:
        row = conn.execute("SELECT to_regclass(%s)", (name,)).fetchone()
    return row[0] is not None

def test_first_run_applies_the_real_migrations(test_db):
    with connect() as conn:
        applied = migrate(conn)

    assert "001_enable_vector.sql" in applied

def test_second_run_applies_nothing(test_db):
    with connect() as conn:
        migrate(conn)

    with connect() as conn:
        assert migrate(conn) == []

def test_broken_migration_leaves_nothing_behind(test_db, tmp_path, monkeypatch):
    (tmp_path / "001_good.sql").write_text("CREATE TABLE good (id int);")
    (tmp_path / "002_broken.sql").write_text("CREATE TABLE demo (id int); SELEC 1")
    monkeypatch.setattr("app.db.MIGRATIONS_DIR", tmp_path)

    with pytest.raises(psycopg.errors.SyntaxError):
        with connect() as conn:
            migrate(conn)

    assert not table_exists("demo")
    assert not table_exists("good")