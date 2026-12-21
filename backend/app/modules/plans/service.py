"""Plans: loads the user's data, runs the finance engine, shapes the answers."""
from contextlib import contextmanager

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.modules.debts import service as debts_service
from app.modules.finance import (
    FinanceError, cashflow, compare_strategies, debt_cost_breakdown,
    early_settlement, stress_test,
)
from app.modules.plans.adapters import to_debt_input
from app.modules.plans.loader import UserData, load_user_data
from app.modules.plans.schemas import (
    DebtCostOut, EarlySettlementOut, StrategiesOut, SummaryOut, WhatIfOut,
)


@contextmanager
def _engine_errors():
    """Report an engine failure (such as fees above the amount borrowed) as a 422."""
    try:
        yield
    except FinanceError as error:
        raise AppError(422, "invalid_plan_input", str(error)) from error


class PlanService:
    """Answers every /plans request for one user."""

    def __init__(self, db: Session, user_id: int):
        self._db = db
        self._user_id = user_id

    def summary(self) -> SummaryOut:
        data = self._load()
        with _engine_errors():
            flow = cashflow(data.profile, data.debts)
            per_debt = [
                DebtCostOut(debt_id=d.id, **vars(debt_cost_breakdown(d)))
                for d in data.debts if d.is_active
            ]
        return SummaryOut(**vars(flow), per_debt=per_debt)

    def strategies(self, extra_monthly: float, goal: str | None) -> StrategiesOut:
        data = self._load()
        with _engine_errors():
            result = compare_strategies(data.debts, extra_monthly, goal or data.goal)
        return StrategiesOut.model_validate(vars(result))

    def what_if(self, extra_monthly: float, income_drop_pct: float,
                goal: str | None) -> WhatIfOut:
        data = self._load()
        with _engine_errors():
            result = stress_test(data.profile, data.debts, income_drop_pct,
                                 extra_monthly, goal or data.goal)
        return WhatIfOut.model_validate({
            "baseline": result.baseline.payoff,
            "scenario": result.scenario.payoff,
            "delta_months": result.delta_months,
            "delta_cost": result.delta_cost,
            "monthly_shortfall": result.monthly_shortfall,
            "affordable": result.affordable,
        })

    def early_settlement(self, debt_id: int) -> EarlySettlementOut:
        debt = debts_service.get_debt(self._db, self._user_id, debt_id)
        with _engine_errors():
            result = early_settlement(to_debt_input(debt))
        return EarlySettlementOut.model_validate(result)

    def _load(self) -> UserData:
        return load_user_data(self._db, self._user_id)
