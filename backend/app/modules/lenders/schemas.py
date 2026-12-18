"""Public reference data schema. Unknown terms stay null."""
from datetime import date

from pydantic import BaseModel, Field


class Lender(BaseModel):
    id: str
    name: str
    type: str
    admin_fee_pct: float | None = Field(ge=0)
    markup_range: list[float] | None
    early_settlement_rule: str | None
    source_url: str
    last_checked: date
