"""Chat client using the OpenAI SDK against any OpenAI-compatible endpoint (e.g. Gemini)."""
import json
from typing import Iterator

from openai import OpenAI

from app.modules.advisor.llm.base import LLMClient, LLMEvent, TextDelta, ToolCall, ToolCallsReady


class OpenAICompatibleClient(LLMClient):
    def __init__(self, api_key: str, base_url: str, model: str):
        self._client = OpenAI(api_key=api_key, base_url=base_url)
        self._model = model

    def stream(self, messages: list[dict], tools: list[dict] | None) -> Iterator[LLMEvent]:
        options = {"tools": tools} if tools else {}
        response = self._client.chat.completions.create(
            model=self._model, messages=messages, stream=True, **options
        )
        partial_calls: dict[int, dict] = {}
        for chunk in response:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if delta.content:
                yield TextDelta(delta.content)
            for piece in delta.tool_calls or []:
                self._merge_tool_call_piece(partial_calls, piece)
        if partial_calls:
            yield ToolCallsReady(self._finish_tool_calls(partial_calls))

    @staticmethod
    def _merge_tool_call_piece(partial_calls: dict[int, dict], piece) -> None:
        call = partial_calls.setdefault(
            piece.index, {"id": "", "name": "", "arguments": "", "extra_content": None})
        call["id"] = piece.id or call["id"]
        call["extra_content"] = (piece.model_extra or {}).get("extra_content") \
            or call["extra_content"]
        if piece.function:
            call["name"] = piece.function.name or call["name"]
            call["arguments"] += piece.function.arguments or ""

    @staticmethod
    def _finish_tool_calls(partial_calls: dict[int, dict]) -> list[ToolCall]:
        calls = []
        for index in sorted(partial_calls):
            raw = partial_calls[index]
            try:
                arguments = json.loads(raw["arguments"] or "{}")
            except json.JSONDecodeError:
                arguments = {}
            # Some providers omit tool-call ids, which later messages must echo.
            calls.append(ToolCall(raw["id"] or f"call_{index}", raw["name"], arguments,
                                  raw["extra_content"]))
        return calls
