import anthropic
import httpx
import pytest

from app.llm.base import LLMError
from app.llm.claude import ClaudeLLM
from tests.fakes import FakeAnthropic, message

SCHEMA = {
    "type": "object",
    "properties": {"title": {"type": "string"}},
    "required": ["title"],
}

def test_extract_returns_the_answer_as_a_dict():
    client = FakeAnthropic(message('{"title": "Junior AI Engineer"}'))
    llm = ClaudeLLM(model="test-model", client=client)

    data = llm.extract("the instructions", "the offer", SCHEMA)

    assert data == {"title": "Junior AI Engineer"}

def test_extract_sends_instructions_and_offer_separately():
    client = FakeAnthropic(message('{"title": "Junior AI Engineer"}'))
    llm = ClaudeLLM(model="test-model", client=client)

    llm.extract("the instructions", "the offer", SCHEMA)

    request = client.requests[0]
    
    assert request["system"] == "the instructions"
    assert request["messages"] == [{"role": "user", "content": "the offer"}]

def test_cut_off_answer_is_error():
    client = FakeAnthropic(message('{"title": "Jun', stop_reason="max_tokens"))
    llm = ClaudeLLM(model="testimodel", client=client)

    with pytest.raises(LLMError, match="max_tokens"):
        llm.extract("the instructions", "the offer", SCHEMA)

def test_failed_call_is_an_llm_error():
    request = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    client = FakeAnthropic(anthropic.APIConnectionError(request=request))
    llm = ClaudeLLM(model="test-model", client=client)

    with pytest.raises(LLMError, match="Claude call failed"):
        llm.extract("the instructions", "the offer", SCHEMA)