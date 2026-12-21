"""Read-only tools: they look things up or simulate, and never change anything."""
from typing import Literal

from pydantic import BaseModel, Field

from app.modules.advisor.tools.base import NoArgs, Tool
from app.modules.advisor.tools.context import ToolContext
from app.modules.advisor.tools.formatting import compact_payoff
from app.modules.debts import service as debts_service
from app.modules.debts.schemas import DebtOut
from app.modules.finance import (
    annualize, effective_monthly_rate, simulate_missed_payments,
)
from app.modules.lenders import service as lenders_service
from app.modules.plans.adapters import to_debt_input
from app.modules.profile import service as profile_service

Goal = Literal["cheapest", "fastest"]


class GetFinancialSummary(Tool):
    name = "get_financial_summary"
    description = ("The user's income, essentials, goal, total debt, monthly installments, free "
                   "cash flow, debt-to-income ratio, risk level and the real cost of each debt.")

    def run(self, ctx: ToolContext, args: NoArgs) -> dict:
        profile = profile_service.get_profile_or_default(ctx.db, ctx.user_id)
        return {
            "profile": profile.model_dump(mode="json"),
            "summary": ctx.plans.summary().model_dump(mode="json"),
        }


class ListDebts(Tool):
    name = "list_debts"
    description = "All of the user's debts with their ids, balances, installments and due dates."

    def run(self, ctx: ToolContext, args: NoArgs) -> dict:
        debts = debts_service.list_debts(ctx.db, ctx.user_id)
        return {"debts": [DebtOut.model_validate(d).model_dump(mode="json") for d in debts]}


class CompareStrategiesArgs(BaseModel):
    extra_monthly: float = Field(default=0, ge=0, description="Extra EGP per month, if any")
    goal: Goal | None = Field(default=None, description="Override the user's goal")


class CompareStrategies(Tool):
    name = "compare_strategies"
    description = ("Simulate paying the debts off with avalanche (highest real rate first) and "
                   "snowball (smallest balance first) and say which fits the user's goal.")
    Args = CompareStrategiesArgs

    def run(self, ctx: ToolContext, args: CompareStrategiesArgs) -> dict:
        goal = args.goal or ctx.goal
        result = ctx.plans.strategies(args.extra_monthly, goal)
        return {
            "goal": goal,
            "extra_monthly": args.extra_monthly,
            "avalanche": compact_payoff(result.avalanche),
            "snowball": compact_payoff(result.snowball),
            "recommended": result.recommended,
        }


class WhatIfArgs(BaseModel):
    extra_monthly: float = Field(default=0, ge=0, description="Extra EGP paid per month")
    income_drop_pct: float = Field(default=0, ge=0, le=100,
                                   description="Percent the monthly income falls (stress test)")
    goal: Goal | None = None


class WhatIf(Tool):
    name = "what_if"
    description = ("Re-run the plan with extra monthly payment and/or an income drop. Also "
                   "reports any monthly shortfall (the stress test).")
    Args = WhatIfArgs

    def run(self, ctx: ToolContext, args: WhatIfArgs) -> dict:
        result = ctx.plans.what_if(args.extra_monthly, args.income_drop_pct, args.goal or ctx.goal)
        return {
            "baseline": compact_payoff(result.baseline),
            "scenario": compact_payoff(result.scenario),
            "delta_months": result.delta_months,
            "delta_cost": result.delta_cost,
            "monthly_shortfall": result.monthly_shortfall,
            "affordable": result.affordable,
        }


class DebtIdArgs(BaseModel):
    debt_id: int = Field(description="Id from list_debts")


class EarlySettlement(Tool):
    name = "early_settlement"
    description = "Is paying one debt off today cheaper than the remaining installments?"
    Args = DebtIdArgs

    def run(self, ctx: ToolContext, args: DebtIdArgs) -> dict:
        return ctx.plans.early_settlement(args.debt_id).model_dump(mode="json")


class MissedPaymentsArgs(BaseModel):
    debt_id: int = Field(description="Id from list_debts")
    months_skipped: int = Field(ge=0, le=60, description="How many installments are missed")
    late_fee: float = Field(ge=0, description="Late fee in EGP per missed installment, "
                                              "given by the user (ask if unknown)")


class SimulateMissedPayments(Tool):
    name = "simulate_missed_payments"
    description = ("Cost of missing installments on one debt: extra money, extra months and the "
                   "new debt-free date. Never guess the late fee; ask the user.")
    Args = MissedPaymentsArgs

    def run(self, ctx: ToolContext, args: MissedPaymentsArgs) -> dict:
        debt = debts_service.get_debt(ctx.db, ctx.user_id, args.debt_id)
        result = simulate_missed_payments(to_debt_input(debt), args.months_skipped, args.late_fee)
        data = vars(result)
        return {**data, "new_debt_free_date": result.new_debt_free_date.isoformat()}


class EffectiveRateArgs(BaseModel):
    amount_financed: float = Field(gt=0, description="Price or loan amount in EGP")
    payment: float = Field(gt=0, description="Monthly installment in EGP")
    n_months: int = Field(gt=0, description="Number of installments")
    upfront_fees: float = Field(default=0, ge=0, description="Admin or other upfront fees, EGP")


class EffectiveRate(Tool):
    name = "effective_rate"
    description = ("The real rate hidden in a flat-rate installment offer: monthly, nominal "
                   "annual and compounded annual, plus the total hidden cost.")
    Args = EffectiveRateArgs

    def run(self, ctx: ToolContext, args: EffectiveRateArgs) -> dict:
        monthly = effective_monthly_rate(args.amount_financed, args.payment, args.n_months,
                                         args.upfront_fees)
        total_cost = args.payment * args.n_months + args.upfront_fees
        return {
            "effective_monthly_rate": monthly,
            **annualize(monthly),
            "total_cost": round(total_cost, 2),
            "hidden_cost": round(total_cost - args.amount_financed, 2),
        }


class LookupLenderArgs(BaseModel):
    query: str = Field(min_length=1, description="Lender name or id, e.g. 'valu' or 'CIB'")


class LookupLender(Tool):
    name = "lookup_lender"
    description = ("Reference facts about an Egyptian lender: published fees, markup range, "
                   "early-settlement rule and source. null means unknown, not zero; these are "
                   "not the user's actual terms.")
    Args = LookupLenderArgs

    def run(self, ctx: ToolContext, args: LookupLenderArgs) -> dict:
        query = args.query.strip().lower()
        matches = [lender for lender in lenders_service.list_lenders()
                   if query in lender.id.lower() or query in lender.name.lower()]
        return {"matches": [m.model_dump(mode="json") for m in matches]}


READ_TOOLS: list[type[Tool]] = [
    GetFinancialSummary, ListDebts, CompareStrategies, WhatIf, EarlySettlement,
    SimulateMissedPayments, EffectiveRate, LookupLender,
]
