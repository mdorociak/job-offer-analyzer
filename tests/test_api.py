import pytest
from fastapi.testclient import TestClient

from app.llm.base import LLMError
from app.llm.factory import get_llm
from app.main import app
from tests.fakes import FakeLLM
from tests.test_offers import OFFER, answer

class BrokenLLM:
    def extract(self, system, text, schema):
        raise LLMError("Claude stopped early: max_tokens")

@pytest.fixture
def client(test_db):
    app.dependency_overrides[get_llm] = lambda: FakeLLM(answer())
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def test_created_offer_can_be_read_back(client):
    created = client.post("/offers", data={"text": OFFER})

    assert created.status_code == 201
    offer_id = created.json()["id"]
    assert client.get(f"/offers/{offer_id}").json() == created.json()

def test_empty_text_is_rejected(client):
    assert client.post("/offers", data={"text": "    "}).status_code == 422

def test_unknown_offer_is_404(client):
    assert client.get("offers/999999").status_code == 404

def test_model_failure_is_502_and_saves_nothing(client):
    app.dependency_overrides[get_llm] = lambda: BrokenLLM()

    response = client.post("offers", data={"text": OFFER})

    assert response.status_code == 502
    assert "max_tokens" in response.json()["detail"]
    assert client.get("offers/1").status_code == 404