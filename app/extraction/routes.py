from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, ValidationError

from app.db import connect
from app.extraction.models import JobOffer
from app.extraction.offers import extract_offer
from app.extraction.storage import load_offer, save_offer
from app.extraction.documents import DocumentError, read_pdf
from app.llm.base import LLM, LLMError
from app.llm.factory import get_llm

router = APIRouter()

class SavedOffer(BaseModel):
    id: int
    offer: JobOffer

def read_input(text: str | None, file: UploadFile | None) -> str:
    given = [value for value in (text, file) if value is not None]
    if len(given) != 1:
        raise DocumentError("Send exactly one of: text, file.")

    if file is not None:
        return read_pdf(file.file.read())
    if not text.strip():
        raise DocumentError("The offer text is empty.")
    return text

@router.post("/offers", status_code=201)
def create_offer(
    llm: Annotated[LLM, Depends(get_llm)],
    text: Annotated[str | None, Form()] = None,
    file: Annotated[UploadFile | None, File()] = None,
) -> SavedOffer:
    try:
        text = read_input(text, file)
    except DocumentError as error:
        raise HTTPException(422, str(error)) from error

    try:
        offer = extract_offer(llm, text)
    except (LLMError, ValidationError) as error:
        raise HTTPException(502, f"The model could not read this offer: {error}") from error

    with connect() as conn:
        offer_id = save_offer(conn, text, offer)
    return SavedOffer(id=offer_id, offer=offer)

@router.get("/offers/{offer_id}")
def get_offer(offer_id: int) -> SavedOffer:
    with connect() as conn:
        offer = load_offer(conn, offer_id)
    if offer is None:
        raise HTTPException(404, f"Offer {offer_id} doesn't exist.")
    return SavedOffer(id=offer_id, offer=offer)