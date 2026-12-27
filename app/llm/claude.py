import json
from typing import Any

import anthropic

from app.llm.base import ChatResponse, LLMError

MAX_TOKENS = 4096

class ClaudeLLM:
    def __init__(self, model: str, client: anthropic.Anthropic | None = None):
        self.model = model
        self.client = client or anthropic.Anthropic()

    def extract(self, system: str, text: str, schema: dict[str, Any]) -> dict[str, Any]:
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=MAX_TOKENS,
                system=system,
                messages=[{"role": "user", "content": text}],
                output_config={
                    "format": {
                        "type": "json_schema",
                        "schema": anthropic.transform_schema(schema),
                    }
                },
            )
        except anthropic.APIError as error:
            raise LLMError(f"Claude call failed: {error}") from error

        if response.stop_reason != "end_turn":
            raise LLMError(f"Claude stopped early: {response.stop_reason}")

        answer = next(block.text for block in response.content if block.type == "text")
        return json.loads(answer)


    def chat(self, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> ChatResponse:
        raise NotImplementedError("chat comes later")