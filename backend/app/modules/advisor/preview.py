"""Before/after figures shown on a proposal card, computed by the finance engine."""
from copy import copy

from sqlalchemy.orm import Session

from app.modules.finance import DebtInput, FinanceError, ProfileInput, cashflow, compare_strategies
from app.modules.plans.loader import UserData, load_user_data


def _snapshot(profile: ProfileInput, debts: list[DebtInput], goal: str) -> dict:
    flow = cashflow(profile, debts)
    snapshot = {
        "monthly_obligations": flow.monthly_obligations,
        "free_cash_flow": flow.free_cash_flow,
        "dti": flow.dti,
        "risk_level": flow.risk_level,
        "months_to_debt_free": None,
        "total_paid": None,
    }
    try:
        best = compare_strategies(debts, 0.0, goal).best
    except FinanceError:
        return snapshot
    snapshot["months_to_debt_free"] = best.months_to_debt_free
    snapshot["total_paid"] = best.total_paid
    return snapshot


class ProposalPreview:
    """Applies a proposed change in memory and compares the user's situation before/after."""

    def __init__(self, db: Session, user_id: int):
        self._data: UserData = load_user_data(db, user_id)

    def for_new_debt(self, debt: DebtInput) -> dict:
        return self._compare(self._data.profile, [*self._data.debts, debt])

    def for_changed_debt(self, debt: DebtInput) -> dict:
        debts = [debt if d.id == debt.id else d for d in self._data.debts]
        return self._compare(self._data.profile, debts)

    def for_removed_debt(self, debt_id: int) -> dict:
        return self._compare(self._data.profile,
                             [d for d in self._data.debts if d.id != debt_id])

    def for_profile(self, profile: ProfileInput, goal: str) -> dict:
        return self._compare(profile, self._data.debts, goal)

    def _compare(self, profile: ProfileInput, debts: list[DebtInput],
                 goal: str | None = None) -> dict:
        goal = goal or self._data.goal
        return {
            "before": _snapshot(self._data.profile, self._data.debts, self._data.goal),
            "after": _snapshot(copy(profile), debts, goal),
        }
