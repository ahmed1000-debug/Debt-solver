"""Check that figures in an answer come from tool results, not from the model's head."""
import json
import re
from dataclasses import dataclass, field

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩٬٫", "0123456789,.")
# Numbering is not a figure: "1. x", "### 3. x", "**2. x**", "Step 4", "خطوة 2", "Debt #3".
_LIST_MARKER = re.compile(r"(?m)^[\s>#*_•-]*\d+[.):]\s+")
_LABEL_NUMBER = re.compile(r"(?i)(?:\bstep|\bphase|\boption|خطوة|الخطوة|مرحلة)\s*\d+|#\d+")
_NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")
_ROUNDING_STEPS = (0, 1, 2)
_ABSOLUTE_TOLERANCE = 0.011


def extract_numbers(text: str) -> list[float]:
    """Every number in `text`, ignoring list numbering and reading Arabic-Indic digits."""
    cleaned = text.translate(_DIGITS)
    cleaned = _LABEL_NUMBER.sub("", _LIST_MARKER.sub("", cleaned))
    return [float(token.replace(",", "")) for token in _NUMBER.findall(cleaned)]


def _forms(value: float) -> list[float]:
    """The ways one stored figure may be shown: as is, or as a percentage of a ratio.

    Only fractional values (0.1333) can be ratios; a whole number such as 8 months must
    not license "800".
    """
    is_ratio = abs(value) <= 10 and value != int(value)
    return [value, value * 100] if is_ratio else [value]


def _matches(shown: float, stored: float) -> bool:
    for candidate in _forms(stored):
        if abs(shown - candidate) <= _ABSOLUTE_TOLERANCE:
            return True
        if any(abs(shown - round(candidate, k)) < 1e-9 for k in _ROUNDING_STEPS):
            return True
    return False


@dataclass(frozen=True)
class GuardResult:
    ok: bool
    unsupported: list[float] = field(default_factory=list)


class NumberGuard:
    """Flags numbers in an answer that appear in none of the evidence texts."""

    def check(self, answer: str, evidence: list[str]) -> GuardResult:
        known = {n for text in evidence for n in extract_numbers(text)}
        unsupported = [
            n for n in extract_numbers(answer)
            if not any(_matches(n, stored) for stored in known)
        ]
        return GuardResult(ok=not unsupported, unsupported=unsupported)


def result_to_evidence(result: dict) -> str:
    """Tool results become evidence text, so their numbers count as sourced."""
    return json.dumps(result, ensure_ascii=False, default=str)
