import logging

from app.extraction.models import Skill

logger = logging.getLogger(__name__)

def normalize(text: str) -> str:
    return " ".join(text.split()).casefold()

def is_quoted(quote: str, text: str) -> bool:
    quote = normalize(quote)
    return bool(quote) and quote in normalize(text)

def keep_proven(skills: list[Skill], text: str) -> list[Skill]:
    proven = []
    for skill in skills:
        if is_quoted(skill.evidence, text):
            proven.append(skill)
        else:
            logger.warning("Rejected skill %r: no such quote: %r", skill.name, skill.evidence)
    return proven

