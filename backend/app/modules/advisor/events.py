"""Events the agent produces while answering, and their Server-Sent-Events encoding."""
import json
from dataclasses import dataclass, field


@dataclass(frozen=True)
class TokenEvent:
    text: str


@dataclass(frozen=True)
class ToolEvent:
    name: str


@dataclass(frozen=True)
class ProposalEvent:
    proposal: dict  # {id, kind, payload, summary}


@dataclass(frozen=True)
class ToolRecord:
    """One tool run, kept so the conversation can be stored and audited."""

    name: str
    arguments: dict
    result: dict


@dataclass(frozen=True)
class DoneEvent:
    content: str
    tool_log: list[ToolRecord] = field(default_factory=list)


AgentEvent = TokenEvent | ToolEvent | ProposalEvent | DoneEvent


def encode_sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"
