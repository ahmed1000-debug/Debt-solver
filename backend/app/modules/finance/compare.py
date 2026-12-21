"""Compare avalanche and snowball and recommend one for the user's goal."""
from dataclasses import dataclass
from datetime import date

from app.modules.finance.constants import COST_TIE_TOLERANCE
from app.modules.finance.payoff import simulate_payoff
from app.modules.finance.types import DebtInput, Goal, PayoffResult, Strategy


@dataclass(frozen=True)
class StrategyComparison:
    avalanche: PayoffResult
    snowball: PayoffResult
    recommended: Strategy

    @property
    def best(self) -> PayoffResult:
        return self.avalanche if self.recommended == "avalanche" else self.snowball


def recommend(avalanche: PayoffResult, snowball: PayoffResult, goal: Goal) -> Strategy:
    """Pick by the goal's main measure, then the other one; a full tie favors snowball."""
    cost_gap = avalanche.total_paid - snowball.total_paid
    month_gap = avalanche.months_to_debt_free - snowball.months_to_debt_free
    cost_diff = 0 if abs(cost_gap) < COST_TIE_TOLERANCE else cost_gap
    gaps = (cost_diff, month_gap) if goal == "cheapest" else (month_gap, cost_diff)
    for gap in gaps:
        if gap != 0:
            return "avalanche" if gap < 0 else "snowball"
    return "snowball"


def compare_strategies(debts: list[DebtInput], extra_monthly: float,
                       goal: Goal = "cheapest", start: date | None = None) -> StrategyComparison:
    avalanche = simulate_payoff(debts, extra_monthly, "avalanche", start)
    snowball = simulate_payoff(debts, extra_monthly, "snowball", start)
    return StrategyComparison(avalanche, snowball, recommend(avalanche, snowball, goal))
