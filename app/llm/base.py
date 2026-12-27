from dataclasses import dataclass, field
from typing import Any, Protocol

class LLMError(Exception):
    """The model call failed or gave an answer we can't use"""


@dataclass
class ToolCall:
    id: str
    name: str
    input: dict[str, Any]

@dataclass
class ChatResponse:
    text: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0

class LLM(Protocol):
    def extract(self, system: str, text: str, schema: dict[str, Any]) -> dict[str, Any]:
        ...

    def chat(self, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> ChatResponse:
        ...

