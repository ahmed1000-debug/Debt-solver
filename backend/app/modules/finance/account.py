"""A debt that is being paid down inside a simulation."""
from app.modules.finance.amortization import outstanding_principal
from app.modules.finance.constants import EPSILON
from app.modules.finance.debt_cost import debt_effective_rate
from app.modules.finance.types import DebtInput


class DebtAccount:
    """Mutable running state of one debt: its principal, rate and scheduled payment."""

    def __init__(self, debt_id: int, monthly_rate: float, principal: float,
                 payment: float, early_settlement_fee: float):
        self.id = debt_id
        self.monthly_rate = monthly_rate
        self.principal = principal
        self.payment = payment
        self.early_settlement_fee = early_settlement_fee

    @classmethod
    def from_debt(cls, debt: DebtInput) -> "DebtAccount":
        rate = debt_effective_rate(debt)
        return cls(
            debt_id=debt.id,
            monthly_rate=rate,
            principal=outstanding_principal(debt, rate),
            payment=debt.monthly_payment,
            early_settlement_fee=debt.early_settlement_fee,
        )

    @property
    def is_open(self) -> bool:
        return self.principal > EPSILON

    def accrue_interest(self) -> None:
        self.principal *= 1 + self.monthly_rate

    def pay_scheduled(self) -> float:
        """Pay this month's installment (the last one is whatever is left)."""
        amount = min(self.payment, self.principal)
        self._reduce(amount)
        return amount

    def pay_extra(self, available: float) -> float:
        """Put spare money on this debt; closing it early also costs the settlement fee.

        Returns how much of `available` was spent.
        """
        if not self.is_open or available <= 0:
            return 0.0
        payoff_cost = self.principal + self.early_settlement_fee
        if available >= payoff_cost:
            self.principal = 0.0
            return payoff_cost
        self._reduce(available)
        return available

    def _reduce(self, amount: float) -> None:
        self.principal -= amount
        if self.principal <= EPSILON:
            self.principal = 0.0
