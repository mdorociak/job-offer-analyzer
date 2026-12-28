import os

import psycopg
import pytest
from psycopg.conninfo import make_conninfo

SERVER_URL = os.environ.get("DATABASE_URL", "postgresql://app:app@localhost:5432/offers")
TEST_DB = "offers_test"

@pytest.fixture
def test_db(monkeypatch):
    with psycopg.connect(SERVER_URL, autocommit=True) as admin:
        admin.execute(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)")
        admin.execute(f"CREATE DATABASE {TEST_DB}")

    monkeypatch.setenv("DATABASE_URL", make_conninfo(SERVER_URL, dbname=TEST_DB))
    yield

    with psycopg.connect(SERVER_URL, autocommit=True) as admin:
        admin.execute(f"DROP DATABASE {TEST_DB} WITH (FORCE)")