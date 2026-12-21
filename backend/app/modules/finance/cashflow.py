"""Free cash flow, debt-to-income ratio and the risk level built from them.

Risk levels (DTI = monthly installments / monthly income):
  low     DTI below 30%
  medium  DTI from 30% up to and including 50%
  high    DTI above 50%, or free cash flow below zero, or no income
"""
from dataclasses import dataclass

from app.modules.finance.constants import DTI_HIGH_ABOVE, DTI_LOW_BELOW
from app.modules.finance.types import DebtInput, ProfileInput, RiskLevel
from app.modules.finance.utils import round_money


@dataclass(frozen=True)
class CashflowSummary:
    total_debt: float
    monthly_obligations: float
    free_cash_flow: float
    dti: float
    risk_level: RiskLevel


def monthly_obligations(debts: list[DebtInput]) -> float:
    return sum(d.monthly_payment for d in debts if d.is_active)


def debt_to_income(profile: ProfileInput, debts: list[DebtInput]) -> float:
    if profile.monthly_income <= 0:
        return 0.0
    return monthly_obligations(debts) / profile.monthly_income


def risk_level(dti: float, free_cash_flow: float, monthly_income: float = 1.0) -> RiskLevel:
    if free_cash_flow < 0 or monthly_income <= 0 or dti > DTI_HIGH_ABOVE:
        return "high"
    return "low" if dti < DTI_LOW_BELOW else "medium"


def cashflow(profile: ProfileInput, debts: list[DebtInput]) -> CashflowSummary:
    obligations = monthly_obligations(debts)
    free = profile.monthly_income - profile.monthly_essentials - obligations
    dti = debt_to_income(profile, debts)
    return CashflowSummary(
        total_debt=round_money(sum(d.balance for d in debts if d.is_active)),
        monthly_obligations=round_money(obligations),
        free_cash_flow=round_money(free),
        dti=round(dti, 4),
        risk_level=risk_level(dti, free, profile.monthly_income),
    )
