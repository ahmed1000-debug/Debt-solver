"""Fixed wording the guardrails add to or substitute for model answers."""
import json

_DISCLAIMER = {
    "en": "I'm an AI assistant, not a licensed financial advisor. Please check big decisions "
          "against your actual contracts.",
    "ar": "أنا مساعد ذكي ولست مستشارًا ماليًا مرخصًا. راجع قراراتك المهمة مع عقودك الفعلية.",
}
_FALLBACK = {
    "en": "I couldn't confirm the figures in my answer, so here are the verified numbers "
          "from your data:",
    "ar": "مقدرتش أتأكد من الأرقام في إجابتي، فدي الأرقام المؤكدة من بياناتك:",
}
_NOTHING = {
    "en": "I couldn't produce a verified answer. Please rephrase your question.",
    "ar": "مقدرتش أطلّع إجابة مؤكدة. ممكن تعيد صياغة سؤالك؟",
}
_RETRY_REQUEST = (
    "Your answer contains figures that no tool returned: {numbers}. Rewrite it using only "
    "numbers from the tool results above, or call a tool to get them. Do not calculate "
    "anything yourself."
)
_MAX_FACTS = 12


def disclaimer(language: str) -> str:
    return _DISCLAIMER.get(language, _DISCLAIMER["en"])


def retry_request(unsupported: list[float]) -> str:
    return _RETRY_REQUEST.format(numbers=", ".join(f"{n:g}" for n in unsupported))


def _flatten(value, prefix: str = "") -> list[str]:
    """Scalar facts of a nested tool result as 'path: value' lines."""
    if isinstance(value, dict):
        return [line for k, v in value.items() for line in _flatten(v, f"{prefix}{k}.")]
    if isinstance(value, list):
        return [line for i, v in enumerate(value[:3]) for line in _flatten(v, f"{prefix}{i}.")]
    return [f"{prefix.rstrip('.')}: {value}"]


def fallback_answer(language: str, tool_results: list[dict]) -> str:
    facts = [line for result in tool_results for line in _flatten(result)
             if not line.endswith(": None")][:_MAX_FACTS]
    if not facts:
        return _NOTHING.get(language, _NOTHING["en"])
    header = _FALLBACK.get(language, _FALLBACK["en"])
    return header + "\n" + "\n".join(f"- {line}" for line in facts)


def serialize(result: dict) -> str:
    return json.dumps(result, ensure_ascii=False, default=str)
