"""Builders for engine inputs used across the finance tests."""
from app.modules.finance import DebtInput

# 1000 borrowed at exactly 1% a month over 2 months: payment = 1000*0.01/(1-1.01^-2).
ONE_PERCENT_PAYMENT = 507.5124


def make_debt(**changes) -> DebtInput:
    """A zero-rate debt by default: 6000 over 6 months, nothing paid yet."""
    values = dict(
        id=1, name="Phone", balance=6000.0, monthly_payment=1000.0,
        months_left=6, total_months=6, original_amount=6000.0,
        fees_total=0.0, early_settlement_fee=0.0,
    )
    values.update(changes)
    return DebtInput(**values)


def one_percent_debt(**changes) -> DebtInput:
    """2 payments of 507.5124 for a 1000 loan, so the true monthly rate is 1%."""
    values = dict(
        id=1, name="Loan", balance=ONE_PERCENT_PAYMENT * 2,
        monthly_payment=ONE_PERCENT_PAYMENT, months_left=2, total_months=2,
        original_amount=1000.0,
    )
    values.update(changes)
    return make_debt(**values)
