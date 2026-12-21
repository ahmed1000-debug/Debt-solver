"""Month-by-month payoff simulation for one strategy."""
from datetime import date

from app.modules.finance.account import DebtAccount
from app.modules.finance.constants import MAX_SIMULATION_MONTHS
from app.modules.finance.errors import FinanceError
from app.modules.finance.ordering import PayoffOrder, get_order
from app.modules.finance.types import DebtInput, PayoffResult, Strategy, TimelinePoint
from app.modules.finance.utils import add_months, round_money


class PayoffSimulator:
    """Pays every installment, then rolls all spare money onto the next target debt.

    The monthly budget stays constant: today's installments plus `extra_monthly`.
    Whenever a debt ends, its installment becomes spare money for the others.
    """

    def __init__(self, debts: list[DebtInput], extra_monthly: float,
                 order: PayoffOrder, start: date):
        if extra_monthly < 0:
            raise FinanceError("extra monthly payment cannot be negative")
        self._accounts = [DebtAccount.from_debt(d) for d in debts if d.is_active]
        self._budget = sum(a.payment for a in self._accounts) + extra_monthly
        self._order = order
        self._start = start
        self._initial_principal = sum(a.principal for a in self._accounts)
        self._total_paid = 0.0
        self._cleared: list[int] = []
        self._timeline = [self._snapshot(0)]

    def run(self) -> PayoffResult:
        month = 0
        while self._open_accounts():
            month += 1
            if month > MAX_SIMULATION_MONTHS:
                raise FinanceError("the debts are not paid off within 50 years")
            self._run_month()
            self._timeline.append(self._snapshot(month))
        return PayoffResult(
            strategy=self._order.name,
            months_to_debt_free=month,
            debt_free_date=add_months(self._start, month),
            total_paid=round_money(self._total_paid),
            total_interest=round_money(self._total_paid - self._initial_principal),
            order=self._cleared,
            timeline=self._timeline,
        )

    def _open_accounts(self) -> list[DebtAccount]:
        return [a for a in self._accounts if a.is_open]

    def _run_month(self) -> None:
        was_open = self._open_accounts()
        for account in was_open:
            account.accrue_interest()
        spent = sum(account.pay_scheduled() for account in was_open)
        spent += self._spend_spare(self._budget - spent)
        self._total_paid += spent
        self._cleared.extend(a.id for a in was_open if not a.is_open)

    def _spend_spare(self, spare: float) -> float:
        spent = 0.0
        for account in self._order.prioritize(self._open_accounts()):
            spent += account.pay_extra(spare - spent)
        return spent

    def _snapshot(self, month: int) -> TimelinePoint:
        per_debt = {a.id: round_money(a.principal) for a in self._accounts}
        return TimelinePoint(month, round_money(sum(per_debt.values())), per_debt)


def simulate_payoff(debts: list[DebtInput], extra_monthly: float,
                    strategy: Strategy, start: date | None = None) -> PayoffResult:
    return PayoffSimulator(
        debts, extra_monthly, get_order(strategy), start or date.today()
    ).run()
