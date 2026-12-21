"""Tools that propose a change. They save nothing: the user must confirm each proposal."""
from typing import Literal

from pydantic import BaseModel, Field

from app.modules.advisor.preview import ProposalPreview
from app.modules.advisor.tools.base import Tool
from app.modules.advisor.tools.context import ToolContext
from app.modules.debts import service as debts_service
from app.modules.debts.schemas import DebtIn
from app.modules.finance import ProfileInput
from app.modules.plans.adapters import debt_input_from_data
from app.modules.profile import service as profile_service
from app.modules.profile.schemas import ProfileIn

_WAITING = ("Shown to the user as a card. Nothing is saved until they press Confirm. "
            "Do not say the change was made.")


def _result(proposal_id: int, kind: str, change: dict, preview: dict) -> dict:
    return {"status": "awaiting_user_confirmation", "proposal_id": proposal_id, "kind": kind,
            "change": change, "preview": preview, "note": _WAITING}


class AddDebtArgs(BaseModel):
    name: str = Field(description="What was bought, e.g. 'iPhone 15'")
    lender: str = Field(description="Lender or store, e.g. 'Valu'")
    type: Literal["bnpl", "card", "loan", "store"]
    original_amount: float = Field(description="Price or amount borrowed, EGP")
    balance: float = Field(description="Total still to pay (remaining installments), EGP")
    monthly_payment: float = Field(description="Installment per month, EGP")
    total_months: int = Field(description="Installments at the start")
    months_left: int = Field(description="Installments still to pay")
    fees_total: float = Field(default=0, description="Total admin/other fees, EGP")
    early_settlement_fee: float = Field(default=0, description="Fee for paying off early, EGP")
    next_due_date: str = Field(description="Next installment date, YYYY-MM-DD")


class ProposeAddDebt(Tool):
    name = "propose_add_debt"
    description = ("Propose adding a new debt. Ask the user for any missing detail first. "
                   "Returns a preview of how it changes their situation.")
    Args = AddDebtArgs

    def run(self, ctx: ToolContext, args: AddDebtArgs) -> dict:
        data = DebtIn(**args.model_dump())
        preview = ProposalPreview(ctx.db, ctx.user_id).for_new_debt(debt_input_from_data(-1, data))
        change = {"data": data.model_dump(mode="json")}
        proposal = ctx.propose("add_debt", change, preview)
        return _result(proposal.id, "add_debt", change["data"], preview)


class UpdateDebtArgs(BaseModel):
    debt_id: int = Field(description="Id from list_debts")
    name: str | None = None
    lender: str | None = None
    type: Literal["bnpl", "card", "loan", "store"] | None = None
    original_amount: float | None = None
    balance: float | None = None
    monthly_payment: float | None = None
    total_months: int | None = None
    months_left: int | None = None
    fees_total: float | None = None
    early_settlement_fee: float | None = None
    next_due_date: str | None = Field(default=None, description="YYYY-MM-DD")


class ProposeUpdateDebt(Tool):
    name = "propose_update_debt"
    description = "Propose correcting a debt. Send only the fields that change."
    Args = UpdateDebtArgs

    def run(self, ctx: ToolContext, args: UpdateDebtArgs) -> dict:
        debt = debts_service.get_debt(ctx.db, ctx.user_id, args.debt_id)
        merged = {field: getattr(debt, field) for field in DebtIn.model_fields}
        merged.update(args.model_dump(exclude_none=True, exclude={"debt_id"}))
        data = DebtIn(**merged)
        preview = ProposalPreview(ctx.db, ctx.user_id).for_changed_debt(
            debt_input_from_data(args.debt_id, data))
        change = {"debt_id": args.debt_id, "data": data.model_dump(mode="json")}
        proposal = ctx.propose("update_debt", change, preview)
        return _result(proposal.id, "update_debt", change, preview)


class RemoveDebtArgs(BaseModel):
    debt_id: int = Field(description="Id from list_debts")


class ProposeRemoveDebt(Tool):
    name = "propose_remove_debt"
    description = "Propose deleting a debt (for example one added by mistake)."
    Args = RemoveDebtArgs

    def run(self, ctx: ToolContext, args: RemoveDebtArgs) -> dict:
        debt = debts_service.get_debt(ctx.db, ctx.user_id, args.debt_id)
        preview = ProposalPreview(ctx.db, ctx.user_id).for_removed_debt(args.debt_id)
        change = {"debt_id": args.debt_id, "data": {
            "name": debt.name, "lender": debt.lender, "balance": float(debt.balance)}}
        proposal = ctx.propose("remove_debt", change, preview)
        return _result(proposal.id, "remove_debt", change, preview)


class UpdateProfileArgs(BaseModel):
    monthly_income: float | None = Field(default=None, description="Take-home income, EGP/month")
    monthly_essentials: float | None = Field(default=None,
                                             description="Rent, food, bills etc., EGP/month")
    goal: Literal["cheapest", "fastest"] | None = None


class ProposeUpdateProfile(Tool):
    name = "propose_update_profile"
    description = "Propose changing the user's monthly income, essentials or goal."
    Args = UpdateProfileArgs

    def run(self, ctx: ToolContext, args: UpdateProfileArgs) -> dict:
        current = profile_service.get_profile_or_default(ctx.db, ctx.user_id)
        merged = {"monthly_income": current.monthly_income,
                  "monthly_essentials": current.monthly_essentials, "goal": current.goal}
        merged.update(args.model_dump(exclude_none=True))
        data = ProfileIn(**merged)
        preview = ProposalPreview(ctx.db, ctx.user_id).for_profile(
            ProfileInput(data.monthly_income, data.monthly_essentials), data.goal)
        change = {"data": data.model_dump(mode="json")}
        proposal = ctx.propose("update_profile", change, preview)
        return _result(proposal.id, "update_profile", change["data"], preview)


PROPOSAL_TOOLS: list[type[Tool]] = [
    ProposeAddDebt, ProposeUpdateDebt, ProposeRemoveDebt, ProposeUpdateProfile,
]
