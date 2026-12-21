"""What happens to the plan if income drops?"""
from dataclasses import dataclass
from datetime import date

from app.modules.finance.cashflow import CashflowSummary, cashflow
from app.modules.finance.compare import compare_strategies
from app.modules.finance.errors import FinanceError
from app.modules.finance.types import DebtInput, Goal, PayoffResult, ProfileInput
from app.modules.finance.utils import round_money


@dataclass(frozen=True)
class PlanScenario:
    extra_monthly: float
    cashflow: CashflowSummary
    payoff: PayoffResult


@dataclass(frozen=True)
class StressResult:
    income_drop_pct: float
    baseline: PlanScenario
    scenario: PlanScenario
    delta_months: int
    delta_cost: float
    monthly_shortfall: float  # what the user cannot cover each month after the drop
    affordable: bool


def _build_scenario(profile: ProfileInput, debts: list[DebtInput], extra_monthly: float,
                    goal: Goal, start: date | None) -> PlanScenario:
    best = compare_strategies(debts, extra_monthly, goal, start).best
    return PlanScenario(extra_monthly, cashflow(profile, debts), best)


def stress_test(profile: ProfileInput, debts: list[DebtInput], income_drop_pct: float,
                extra_monthly: float = 0.0, goal: Goal = "cheapest",
                start: date | None = None) -> StressResult:
    """Re-run the plan with lower income. The lost income comes out of the extra payment first."""
    if not 0 <= income_drop_pct <= 100:
        raise FinanceError("income drop must be between 0 and 100 percent")
    lost_income = profile.monthly_income * income_drop_pct / 100
    reduced = ProfileInput(profile.monthly_income - lost_income, profile.monthly_essentials)

    baseline = _build_scenario(profile, debts, extra_monthly, goal, start)
    scenario = _build_scenario(
        reduced, debts, max(0.0, extra_monthly - lost_income), goal, start
    )
    shortfall = max(0.0, -scenario.cashflow.free_cash_flow)
    return StressResult(
        income_drop_pct=income_drop_pct,
        baseline=baseline,
        scenario=scenario,
        delta_months=scenario.payoff.months_to_debt_free - baseline.payoff.months_to_debt_free,
        delta_cost=round_money(scenario.payoff.total_paid - baseline.payoff.total_paid),
        monthly_shortfall=round_money(shortfall),
        affordable=shortfall == 0,
    )
