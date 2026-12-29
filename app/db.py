import os
import psycopg
from pathlib import Path

MIGRATIONS_DIR = Path(__file__).parent / "migrations"

def connect() -> psycopg.Connection:
    return psycopg.connect(os.environ["DATABASE_URL"])

def migrate(conn: psycopg.Connection) -> list[str]:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS schema_migrations("
        " name text PRIMARY KEY,"
        " applied_at timestamptz NOT NULL DEFAULT now())"
    )

    rows = conn.execute("SELECT name FROM schema_migrations").fetchall()
    done = {row[0] for row in rows}

    newly_applied: list[str] = []
    for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
        if path.name in done:
            continue

        sql = path.read_text(encoding="utf-8")
        conn.execute(sql)
        conn.execute(
            "INSERT INTO schema_migrations (name) VALUES (%s)", 
            (path.name,),
        )
        newly_applied.append(path.name)
        
    return newly_applied


if __name__ == "__main__":
    with connect() as conn:
        print("Applied:", migrate(conn) or "nothing new")