import pytest

from app.extraction.evidence import is_quoted, keep_proven
from app.extraction.models import Skill

OFFER = """Wymagania:
- bardzo dobra znajomość
  Pythona i SQL
- mile widziany Docker"""

@pytest.mark.parametrize(
    "quote",
    [
        "mile widziany Docker",
        "MILE WIDZIANY DOCKER",
        "bardzo dobra znajomość Pythona i SQL",
        "mile\u00a0widziany   Docker",
    ]
)

def test_quote_from_the_offer_is_found(quote):
    assert is_quoted(quote, OFFER)

@pytest.mark.parametrize("quote", ["znajomość Kubernetes", "", "   "])
def test_missing_or_empty_quote_is_not_found(quote):
    assert not is_quoted(quote, OFFER)

def test_skill_without_proof_is_dropped_and_logged(caplog):
    docker = Skill(name="Docker", evidence="mile widziany Docker")
    kubernetes = Skill(name="Kubernetes", evidence="znajomość Kubernetesa")

    assert keep_proven([docker, kubernetes], OFFER) == [docker]
    assert "Rejected skill 'Kubernetes'" in caplog.text