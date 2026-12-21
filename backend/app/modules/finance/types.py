"""Plain data types shared by the whole engine. No FastAPI or database imports."""
from dataclasses import dataclass
from datetime import date
from typing import Literal

Strategy = Literal["avalanche", "snowball"]
Goal = Literal["cheapest", "fastest"]
RiskLevel = Literal["low", "medium", "high"]


@dataclass(frozen=True)
class DebtInput:
    """One installment debt.

    `balance` is the total still payable (remaining installments, markup included),
    so for a regular debt it equals monthly_payment * months_left.
    """

    id: int
    name: str
    balance: float
    monthly_payment: float
    months_left: int
    total_months: int
    original_amount: float
    fees_total: float = 0.0
    early_settlement_fee: float = 0.0

    @property
    def is_active(self) -> bool:
        return self.balance > 0 and self.months_left > 0


@dataclass(frozen=True)
class ProfileInput:
    monthly_income: float
    monthly_essentials: float


@dataclass(frozen=True)
class TimelinePoint:
    month: int
    total_balance: float
    per_debt: dict[int, float]


@dataclass(frozen=True)
class PayoffResult:
    strategy: Strategy
    months_to_debt_free: int
    debt_free_date: date
    total_paid: float
    total_interest: float  # everything paid beyond the principal still owed today
    order: list[int]  # debt ids in the order they are cleared
    timeline: list[TimelinePoint]
