"""The cost of skipping installments. The late fee is always supplied by the user."""
from dataclasses import dataclass
from datetime import date

from app.modules.finance.account import DebtAccount
from app.modules.finance.constants import MAX_SIMULATION_MONTHS
from app.modules.finance.errors import FinanceError
from app.modules.finance.types import DebtInput
from app.modules.finance.utils import add_months, round_money


@dataclass(frozen=True)
class MissedPaymentResult:
    months_skipped: int
    late_fee_per_miss: float
    baseline_months: int
    scenario_months: int
    extra_months: int
    baseline_total: float
    scenario_total: float
    extra_cost: float
    new_debt_free_date: date


def _run(debt: DebtInput, months_skipped: int, late_fee: float) -> tuple[int, float]:
    """Months and money needed to clear one debt, skipping its first installments."""
    account = DebtAccount.from_debt(debt)
    total_paid = late_fee * months_skipped
    months = 0
    while account.is_open:
        months += 1
        if months > MAX_SIMULATION_MONTHS:
            raise FinanceError("the installment no longer covers the interest")
        account.accrue_interest()
        if months > months_skipped:
            total_paid += account.pay_scheduled()
    return months, total_paid


def simulate_missed_payments(debt: DebtInput, months_skipped: int, late_fee: float,
                             start: date | None = None) -> MissedPaymentResult:
    """Skip the next `months_skipped` installments: interest keeps growing and each miss
    costs `late_fee` (EGP), then the normal installment resumes."""
    if not debt.is_active:
        raise FinanceError("this debt is already paid")
    if months_skipped < 0 or late_fee < 0:
        raise FinanceError("skipped months and late fee cannot be negative")
    base_months, base_total = _run(debt, 0, 0.0)
    months, total = _run(debt, months_skipped, late_fee)
    return MissedPaymentResult(
        months_skipped=months_skipped,
        late_fee_per_miss=late_fee,
        baseline_months=base_months,
        scenario_months=months,
        extra_months=months - base_months,
        baseline_total=round_money(base_total),
        scenario_total=round_money(total),
        extra_cost=round_money(total - base_total),
        new_debt_free_date=add_months(start or date.today(), months),
    )
