"""The true cost of one debt, computed from its original terms."""
from dataclasses import dataclass

from app.modules.finance.rates import annualize, effective_monthly_rate
from app.modules.finance.types import DebtInput
from app.modules.finance.utils import round_money


@dataclass(frozen=True)
class CostBreakdown:
    effective_monthly_rate: float
    effective_annual_rate: float
    total_cost: float  # every installment plus fees, over the whole life of the debt
    hidden_cost: float  # total_cost minus what was actually borrowed


def debt_effective_rate(debt: DebtInput) -> float:
    return effective_monthly_rate(
        debt.original_amount, debt.monthly_payment, debt.total_months, debt.fees_total
    )


def debt_cost_breakdown(debt: DebtInput) -> CostBreakdown:
    monthly = debt_effective_rate(debt)
    total_cost = debt.monthly_payment * debt.total_months + debt.fees_total
    return CostBreakdown(
        effective_monthly_rate=monthly,
        effective_annual_rate=annualize(monthly)["effective_annual"],
        total_cost=round_money(total_cost),
        hidden_cost=round_money(total_cost - debt.original_amount),
    )
