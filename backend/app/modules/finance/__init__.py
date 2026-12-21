"""Pure financial engine: no database or web imports. Used by the plans API and AI tools."""
from app.modules.finance.cashflow import CashflowSummary, cashflow
from app.modules.finance.compare import StrategyComparison, compare_strategies
from app.modules.finance.debt_cost import CostBreakdown, debt_cost_breakdown
from app.modules.finance.errors import FinanceError
from app.modules.finance.missed import MissedPaymentResult, simulate_missed_payments
from app.modules.finance.payoff import simulate_payoff
from app.modules.finance.rates import annualize, effective_monthly_rate
from app.modules.finance.settlement import SettlementResult, early_settlement
from app.modules.finance.stress import StressResult, stress_test
from app.modules.finance.types import (
    DebtInput,
    Goal,
    PayoffResult,
    ProfileInput,
    RiskLevel,
    Strategy,
    TimelinePoint,
)

__all__ = [
    "CashflowSummary", "CostBreakdown", "DebtInput", "FinanceError", "Goal",
    "MissedPaymentResult", "PayoffResult", "ProfileInput", "RiskLevel",
    "SettlementResult", "Strategy", "StrategyComparison", "StressResult",
    "TimelinePoint", "annualize", "cashflow", "compare_strategies",
    "debt_cost_breakdown", "early_settlement", "effective_monthly_rate",
    "simulate_missed_payments", "simulate_payoff", "stress_test",
]
