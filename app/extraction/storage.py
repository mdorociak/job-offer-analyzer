import psycopg
from psycopg.types.json import Jsonb

from app.extraction.models import JobOffer

def save_offer(conn: psycopg.Connection, text: str, offer: JobOffer) -> int:
    row = conn.execute(
        "INSERT INTO offers (text, data) VALUES (%s, %s) RETURNING id",
        (text, Jsonb(offer.model_dump(mode="json"))),
    ).fetchone()
    return row[0]

def load_offer(conn: psycopg.Connection, offer_id: int) -> JobOffer | None:
    row = conn.execute("SELECT data FROM offers WHERE id =%s", (offer_id,)).fetchone()
    if row is None:
        return None
    return JobOffer.model_validate(row[0])
