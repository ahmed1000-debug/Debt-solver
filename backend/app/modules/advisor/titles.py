"""A short chat title, written by the model after a conversation's first answer."""
import logging

from app.modules.advisor.llm import LLMClient, TextDelta

log = logging.getLogger("debt_solver.advisor")

MAX_TITLE_LENGTH = 50
_ASK = (
    "Write a title for this chat: at most 5 words, in the same language as the user's "
    "question, no quotes, no final punctuation. Reply with the title only."
)
_QUOTES = " \t\r\n\"'`*#«»“”"


def clean_title(raw: str) -> str:
    """First line of the reply without quotes or markdown, cut to a sidebar-friendly length."""
    lines = [line for line in raw.strip().splitlines() if line.strip()]
    title = lines[0].strip(_QUOTES).rstrip(".:!؟?") if lines else ""
    return title[:MAX_TITLE_LENGTH].strip()


class TitleWriter:
    def __init__(self, llm: LLMClient):
        self._llm = llm

    def write(self, question: str, answer: str) -> str | None:
        """The title, or None if the model failed or returned nothing usable."""
        messages = [
            {"role": "system", "content": _ASK},
            {"role": "user", "content": f"Question: {question[:400]}\n\nAnswer: {answer[:600]}"},
        ]
        try:
            raw = "".join(e.text for e in self._llm.stream(messages, None) if isinstance(e, TextDelta))
        except Exception:  # a missing title must never break the chat
            log.warning("Could not write a chat title", exc_info=True)
            return None
        return clean_title(raw) or None
