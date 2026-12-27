import os

from app.llm.base import LLM
from app.llm.claude import ClaudeLLM

def get_llm() -> LLM:
    provider = os.environ["LLM_PROVIDER"]
    model = os.environ["LLM_MODEL"]

    if provider == "anthropic":
        return ClaudeLLM(model=model)

    raise ValueError(f"Unknown LLM_PROVIDER: {provider!r}")