"""Turn a debt's remaining installments into the principal still owed today."""
from app.modules.finance.constants import EPSILON
from app.modules.finance.types import DebtInput


def remaining_cashflows(debt: DebtInput) -> list[float]:
    """Installments still to be paid; the last one clears whatever balance is left."""
    if not debt.is_active:
        return []
    flows: list[float] = []
    remaining = debt.balance
    for _ in range(debt.months_left - 1):
        payment = min(debt.monthly_payment, remaining)
        flows.append(payment)
        remaining -= payment
    if remaining > EPSILON:
        flows.append(remaining)
    return flows


def outstanding_principal(debt: DebtInput, monthly_rate: float) -> float:
    """Present value of the remaining installments at the debt's own rate.

    This is what must be repaid today if the lender rebates the interest not yet earned.
    """
    return sum(
        flow / (1 + monthly_rate) ** month
        for month, flow in enumerate(remaining_cashflows(debt), start=1)
    )
