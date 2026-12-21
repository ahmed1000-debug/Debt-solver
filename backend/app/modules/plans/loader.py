"""Load a user's profile and debts as engine inputs (shared by plans and the advisor)."""
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.modules.debts import service as debts_service
from app.modules.finance import DebtInput, ProfileInput
from app.modules.plans.adapters import profile_goal, to_debt_input, to_profile_input
from app.modules.profile import service as profile_service


@dataclass(frozen=True)
class UserData:
    profile: ProfileInput
    debts: list[DebtInput]
    goal: str


def load_user_data(db: Session, user_id: int) -> UserData:
    profile = profile_service.get_profile(db, user_id)
    debts = [to_debt_input(d) for d in debts_service.list_debts(db, user_id)]
    return UserData(to_profile_input(profile), debts, profile_goal(profile))
