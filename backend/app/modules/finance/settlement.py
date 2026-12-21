"""Is paying a debt off today cheaper than paying the remaining installments?"""
from dataclasses import dataclass

from app.modules.finance.amortization import outstanding_principal
from app.modules.finance.debt_cost import debt_effective_rate
from app.modules.finance.types import DebtInput
from app.modules.finance.utils import round_money


@dataclass(frozen=True)
class SettlementResult:
    payoff_now: float
    remaining_scheduled: float
    savings: float
    worth_it: bool


def early_settlement(debt: DebtInput) -> SettlementResult:
    """Compare the cost of settling today with the installments still due.

    Assumes the lender removes the interest not yet earned, so paying today costs the
    principal still owed (the remaining installments discounted at the debt's own
    rate) plus the early-settlement fee.
    """
    if not debt.is_active:
        return SettlementResult(0.0, 0.0, 0.0, False)
    principal = outstanding_principal(debt, debt_effective_rate(debt))
    payoff_now = principal + debt.early_settlement_fee
    savings = debt.balance - payoff_now
    return SettlementResult(
        payoff_now=round_money(payoff_now),
        remaining_scheduled=round_money(debt.balance),
        savings=round_money(savings),
        worth_it=savings > 0,
    )
