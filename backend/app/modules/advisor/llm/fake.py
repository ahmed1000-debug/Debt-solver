"""Scripted model for tests and offline demos: replays prepared replies, calls no API."""
from typing import Iterator

from app.modules.advisor.llm.base import LLMClient, LLMEvent, TextDelta, ToolCall, ToolCallsReady


def say(text: str) -> list[LLMEvent]:
    """A reply that is plain text, delivered in a few small chunks."""
    words = text.split(" ")
    chunks = [" ".join(words[i:i + 3]) + (" " if i + 3 < len(words) else "")
              for i in range(0, len(words), 3)]
    return [TextDelta(chunk) for chunk in chunks]


def call_tools(*calls: tuple[str, dict]) -> list[LLMEvent]:
    """A reply asking to run tools: each item is (tool name, arguments)."""
    return [ToolCallsReady([
        ToolCall(f"call_{i}", name, arguments) for i, (name, arguments) in enumerate(calls)
    ])]


class FakeLLM(LLMClient):
    """Returns the scripted replies in order and records every request it receives."""

    def __init__(self, replies: list[list[LLMEvent]]):
        self._replies = list(replies)
        self.requests: list[dict] = []

    def stream(self, messages: list[dict], tools: list[dict] | None) -> Iterator[LLMEvent]:
        self.requests.append({"messages": [dict(m) for m in messages], "tools": tools})
        if not self._replies:
            raise AssertionError("FakeLLM was asked for more replies than were scripted")
        yield from self._replies.pop(0)
