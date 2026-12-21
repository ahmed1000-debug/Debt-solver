"""Convert stored debts and profiles into the engine's plain inputs."""
from app.modules.finance import DebtInput, ProfileInput


def to_debt_input(debt) -> DebtInput:
    return DebtInput(
        id=debt.id,
        name=debt.name,
        balance=float(debt.balance),
        monthly_payment=float(debt.monthly_payment),
        months_left=debt.months_left,
        total_months=debt.total_months,
        original_amount=float(debt.original_amount),
        fees_total=float(debt.fees_total),
        early_settlement_fee=float(debt.early_settlement_fee),
    )


def debt_input_from_data(debt_id: int, data) -> DebtInput:
    """Build an engine debt from validated DebtIn data that is not stored yet."""
    return DebtInput(
        id=debt_id, name=data.name, balance=data.balance,
        monthly_payment=data.monthly_payment, months_left=data.months_left,
        total_months=data.total_months, original_amount=data.original_amount,
        fees_total=data.fees_total, early_settlement_fee=data.early_settlement_fee,
    )


def to_profile_input(profile) -> ProfileInput:
    """A user who has not onboarded yet is treated as having no income."""
    if profile is None:
        return ProfileInput(monthly_income=0.0, monthly_essentials=0.0)
    return ProfileInput(
        monthly_income=float(profile.monthly_income),
        monthly_essentials=float(profile.monthly_essentials),
    )


def profile_goal(profile) -> str:
    return profile.goal if profile is not None else "cheapest"
