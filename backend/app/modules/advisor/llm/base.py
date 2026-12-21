"""What the agent needs from any language model, kept independent of vendors."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Iterator


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: dict = field(default_factory=dict)
    # Opaque provider data that must be sent back with the call (e.g. Gemini's
    # thought signature). Never interpreted, only echoed.
    extra_content: dict | None = None


@dataclass(frozen=True)
class TextDelta:
    text: str


@dataclass(frozen=True)
class ToolCallsReady:
    """Sent once, at the end of a reply that asks to run tools."""

    calls: list[ToolCall]


LLMEvent = TextDelta | ToolCallsReady


class LLMClient(ABC):
    @abstractmethod
    def stream(self, messages: list[dict], tools: list[dict] | None) -> Iterator[LLMEvent]:
        """Stream one model reply for OpenAI-style `messages` and function `tools`."""
