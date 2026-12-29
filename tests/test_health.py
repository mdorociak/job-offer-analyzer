import pytest
from fastapi.testclient import TestClient

from app.db import connect
from app.main import app

@pytest.fixture
def client(test_db):
    with TestClient(app) as client:
        yield client

def test_healthy(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["database"] == "ok"
    assert response.json()["vector"] is not None

def test_missing_extension(client):
    with connect() as conn:
        conn.execute("DROP EXTENSION vector")

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"database": "ok", "vector": None}

def test_database_unavailable(client, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://app:app@localhost:1/offers")

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"database": "unavailable", "vector": None}