"""Request and response shapes of /plans (see Appendix B of the project plan)."""
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Goal = Literal["cheapest", "fastest"]
RiskLevel = Literal["low", "medium", "high"]
Strategy = Literal["avalanche", "snowball"]


class _FromEngine(BaseModel):
    """Base for shapes built straight from the engine's dataclasses."""

    model_config = ConfigDict(from_attributes=True)


class DebtCostOut(_FromEngine):
    debt_id: int
    effective_monthly_rate: float
    effective_annual_rate: float
    total_cost: float
    hidden_cost: float


class SummaryOut(_FromEngine):
    total_debt: float
    monthly_obligations: float
    free_cash_flow: float
    dti: float
    risk_level: RiskLevel
    per_debt: list[DebtCostOut]


class TimelinePointOut(_FromEngine):
    month: int
    total_balance: float
    per_debt: dict[int, float]


class PayoffResultOut(_FromEngine):
    strategy: Strategy
    months_to_debt_free: int
    debt_free_date: date
    total_paid: float
    total_interest: float
    order: list[int]
    timeline: list[TimelinePointOut]


class StrategiesIn(BaseModel):
    extra_monthly: float = Field(default=0, ge=0)
    goal: Goal | None = Field(default=None, description="Defaults to the profile's goal")


class StrategiesOut(BaseModel):
    avalanche: PayoffResultOut
    snowball: PayoffResultOut
    recommended: Strategy


class WhatIfIn(BaseModel):
    extra_monthly: float = Field(default=0, ge=0)
    income_drop_pct: float = Field(default=0, ge=0, le=100)
    goal: Goal | None = None


class WhatIfOut(BaseModel):
    baseline: PayoffResultOut
    scenario: PayoffResultOut
    delta_months: int
    delta_cost: float
    monthly_shortfall: float
    affordable: bool


class EarlySettlementIn(BaseModel):
    debt_id: int


class EarlySettlementOut(_FromEngine):
    payoff_now: float
    remaining_scheduled: float
    savings: float
    worth_it: bool
