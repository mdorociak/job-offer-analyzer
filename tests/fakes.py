import copy

from anthropic.types import Message, TextBlock, Usage

def message(text: str, stop_reason: str = "end_turn") -> Message:
    return Message(
        id="msg", type="message", role="assistant", model="fake",
        content=[TextBlock(type="text", text=text)],
        stop_reason=stop_reason, stop_sequence=None,
        usage=Usage(input_tokens=100, output_tokens=10),
    )

class FakeAnthropic:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.requests: list[dict] = []
        self.messages = self

    def create(self, **kwargs):
        self.requests.append(copy.deepcopy(kwargs))
        if not self.responses:
            raise AssertionError("the model was called more times than scripted")
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
            
        return response