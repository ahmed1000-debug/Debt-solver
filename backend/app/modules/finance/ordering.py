"""Which debt receives the spare money first: one class per strategy."""
from abc import ABC, abstractmethod

from app.modules.finance.account import DebtAccount
from app.modules.finance.types import Strategy


class PayoffOrder(ABC):
    name: Strategy

    @abstractmethod
    def sort_key(self, account: DebtAccount) -> tuple:
        """Accounts with smaller keys are paid first."""

    def prioritize(self, accounts: list[DebtAccount]) -> list[DebtAccount]:
        return sorted(accounts, key=self.sort_key)


class AvalancheOrder(PayoffOrder):
    """Highest real rate first: the cheapest way out."""

    name = "avalanche"

    def sort_key(self, account: DebtAccount) -> tuple:
        return (-account.monthly_rate, account.principal, account.id)


class SnowballOrder(PayoffOrder):
    """Smallest balance first: the quickest first win."""

    name = "snowball"

    def sort_key(self, account: DebtAccount) -> tuple:
        return (account.principal, -account.monthly_rate, account.id)


_ORDERS: dict[str, type[PayoffOrder]] = {
    AvalancheOrder.name: AvalancheOrder,
    SnowballOrder.name: SnowballOrder,
}


def get_order(strategy: Strategy) -> PayoffOrder:
    try:
        return _ORDERS[strategy]()
    except KeyError:
        raise ValueError(f"Unknown strategy: {strategy}") from None
