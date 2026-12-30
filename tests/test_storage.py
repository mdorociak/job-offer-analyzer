import pytest

from app.db import connect, migrate
from app.extraction.models import JobOffer
from app.extraction.storage import load_offer, save_offer
from tests.test_offers import answer

@pytest.fixture
def conn(test_db):
    with connect() as conn:
        migrate(conn)
        yield conn

def test_saved_offer_can_be_loaded(conn):
    offer = JobOffer.model_validate(answer(location="Kraków"))

    offer_id = save_offer(conn, "the offer text", offer)

    assert load_offer(conn, offer_id) == offer

def test_unknown_id_gives_none(conn):
    assert load_offer(conn, 99999) is None