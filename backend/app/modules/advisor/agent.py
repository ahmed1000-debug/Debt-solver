"""The tool-calling loop: ask the model, run its tools, repeat, then verify the answer."""
import json
import logging
import time
from typing import Iterator

from app.modules.advisor.events import (
    AgentEvent, DoneEvent, ProposalEvent, TokenEvent, ToolEvent, ToolRecord,
)
from app.modules.advisor.guardrails import (
    NumberGuard, disclaimer, fallback_answer, result_to_evidence, retry_request,
)
from app.modules.advisor.language import detect_language
from app.modules.advisor.llm import LLMClient, TextDelta, ToolCall, ToolCallsReady
from app.modules.advisor.tools import ToolContext, ToolRegistry

_FORCE_ANSWER = "Answer the user now with what you already know. Do not call any tool."
_CHUNK_WORDS = 2
_CHUNK_DELAY = 0.03  # seconds between pieces, so a verified answer types out instead of flashing
_MAX_RETRIES = 2
_log = logging.getLogger("uvicorn.error")


def _tool_call_message(call: ToolCall) -> dict:
    message = {"id": call.id, "type": "function",
               "function": {"name": call.name, "arguments": json.dumps(call.arguments)}}
    if call.extra_content:
        message["extra_content"] = call.extra_content
    return message


def _assistant_tool_message(text: str, calls: list[ToolCall]) -> dict:
    return {"role": "assistant", "content": text or None,
            "tool_calls": [_tool_call_message(c) for c in calls]}


def _chunks(text: str) -> Iterator[str]:
    """Re-stream a verified answer in small pieces so the UI still types it out."""
    words = text.split(" ")
    for i in range(0, len(words), _CHUNK_WORDS):
        piece = " ".join(words[i:i + _CHUNK_WORDS])
        yield piece + (" " if i + _CHUNK_WORDS < len(words) else "")


class AdvisorAgent:
    def __init__(self, llm: LLMClient, registry: ToolRegistry, guard: NumberGuard | None = None,
                 max_steps: int = 6):
        self._llm = llm
        self._registry = registry
        self._guard = guard or NumberGuard()
        self._max_steps = max_steps

    def run(self, messages: list[dict], ctx: ToolContext, language: str,
            known_text: list[str]) -> Iterator[AgentEvent]:
        """Answer one user turn. `known_text` is what the user and chat already said.

        `language` is the default for wording the app adds; the answer's own language wins.
        """
        transcript = list(messages)
        tool_log: list[ToolRecord] = []
        answer = ""
        for _ in range(self._max_steps):
            text, calls = yield from self._step(transcript, self._registry.schemas(),
                                                stream_text=not tool_log)
            if not calls:
                answer = text
                break
            transcript.append(_assistant_tool_message(text, calls))
            yield from self._run_tools(calls, ctx, transcript, tool_log)
        else:
            transcript.append({"role": "user", "content": _FORCE_ANSWER})
            answer, _ = yield from self._step(transcript, None, stream_text=False)

        if tool_log:
            # The reply's own language decides the wording we add, not the question's:
            # the user may have asked for a different language than they wrote in.
            reply_language = detect_language(answer, default=language)
            answer = self._verified(answer, transcript, tool_log, known_text, reply_language)
            answer = f"{answer}\n\n{disclaimer(reply_language)}"
            for piece in _chunks(answer):
                yield TokenEvent(piece)
                time.sleep(_CHUNK_DELAY)
        yield DoneEvent(answer, tool_log)

    def _step(self, transcript: list[dict], tools: list[dict] | None,
              stream_text: bool) -> Iterator[AgentEvent]:
        """One model call. Text is streamed live only when nothing needs verifying yet."""
        text, calls = "", []
        for event in self._llm.stream(transcript, tools):
            if isinstance(event, TextDelta):
                text += event.text
                if stream_text:
                    yield TokenEvent(event.text)
            elif isinstance(event, ToolCallsReady):
                calls = event.calls
        return text, calls

    def _run_tools(self, calls: list[ToolCall], ctx: ToolContext, transcript: list[dict],
                   tool_log: list[ToolRecord]) -> Iterator[AgentEvent]:
        for call in calls:
            result = self._registry.execute(call.name, call.arguments, ctx)
            tool_log.append(ToolRecord(call.name, call.arguments, result))
            transcript.append({"role": "tool", "tool_call_id": call.id,
                               "content": json.dumps(result, ensure_ascii=False, default=str)})
            yield ToolEvent(call.name)
            while ctx.new_proposals:
                yield ProposalEvent(ctx.new_proposals.pop(0))

    def _verified(self, answer: str, transcript: list[dict], tool_log: list[ToolRecord],
                  known_text: list[str], language: str) -> str:
        """Return the answer if its numbers are sourced; else up to two retries, then a safe fallback."""
        evidence = [*known_text, *(result_to_evidence(r.result) for r in tool_log)]
        verdict = self._guard.check(answer, evidence)
        if verdict.ok and answer.strip():
            return answer
        _log.warning("number guard: unsupported %s in %r", verdict.unsupported, answer[:1500])
        for _ in range(_MAX_RETRIES):
            if not answer.strip():
                break
            transcript += [{"role": "assistant", "content": answer},
                           {"role": "user", "content": retry_request(verdict.unsupported)}]
            answer = self._collect(transcript)
            verdict = self._guard.check(answer, evidence)
            if answer.strip() and verdict.ok:
                return answer
            _log.warning("number guard retry: unsupported %s", verdict.unsupported)
        return fallback_answer(language, [r.result for r in tool_log])

    def _collect(self, transcript: list[dict]) -> str:
        """Run a model call without tools and return its full text."""
        return "".join(event.text for event in self._llm.stream(transcript, None)
                       if isinstance(event, TextDelta))
