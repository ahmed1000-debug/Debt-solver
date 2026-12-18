"""Load the small lenders reference dataset once, with schema validation."""
import json
from pathlib import Path

from .schemas import Lender

DATA_FILE = Path(__file__).parent / "data" / "lenders.json"
with DATA_FILE.open(encoding="utf-8") as file:
    LENDERS = [Lender.model_validate(item) for item in json.load(file)]


def list_lenders() -> list[Lender]:
    return list(LENDERS)


def get_lender(id: str) -> Lender | None:
    return next((lender for lender in LENDERS if lender.id == id), None)
