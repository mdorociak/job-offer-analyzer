from pathlib import Path

from app.extraction.evidence import keep_proven
from app.extraction.models import JobOffer
from app.llm.base import LLM

PROMPT_FILE = Path(__file__).parent / "prompts" / "offer_v1.md"

def extract_offer(llm: LLM, text: str) -> JobOffer:
    prompt = PROMPT_FILE.read_text(encoding="utf-8").strip()
    data = llm.extract(prompt, text, JobOffer.model_json_schema())

    offer = JobOffer.model_validate(data)
    offer.required_skills = keep_proven(offer.required_skills, text)
    offer.nice_to_have_skills = keep_proven(offer.nice_to_have_skills, text)
    return offer
