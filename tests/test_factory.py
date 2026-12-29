import pytest

from app.llm.claude import ClaudeLLM
from app.llm.factory import get_llm

def test_anthropic_provider_gives_claude_with_configured_model(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    monkeypatch.setenv("LLM_MODEL", "test-model")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "not-real-key")

    llm = get_llm()

    assert isinstance(llm, ClaudeLLM)
    assert llm.model == "test-model"

def test_unknown_provider_is_error(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "olama")
    monkeypatch.setenv("LLM_MODEL", "test-model")

    with pytest.raises(ValueError, match="olama"):
        get_llm()