"""Reveal the real interest rate hidden inside flat-rate installment offers."""
from app.modules.finance.errors import FinanceError

_MAX_RATE = 1e6
_ITERATIONS = 200


def annuity_present_value(payment: float, n_months: int, rate: float) -> float:
    """Value today of `n_months` equal payments discounted at a monthly rate."""
    if rate == 0:
        return payment * n_months
    return payment * (1 - (1 + rate) ** -n_months) / rate


def effective_monthly_rate(
    amount_financed: float, payment: float, n_months: int, upfront_fees: float = 0.0
) -> float:
    """Monthly rate (IRR) at which `n_months` payments repay what the buyer really got.

    The buyer receives `amount_financed - upfront_fees`, so fees raise the rate.
    Returns 0.0 when the payments do not exceed what was received.
    """
    if payment <= 0 or n_months <= 0:
        raise FinanceError("payment and number of months must be positive")
    received = amount_financed - upfront_fees
    if received <= 0:
        raise FinanceError("upfront fees must be smaller than the amount financed")
    if payment * n_months <= received:
        return 0.0

    low, high = 0.0, 1.0
    while annuity_present_value(payment, n_months, high) > received:
        high *= 2
        if high > _MAX_RATE:
            raise FinanceError("the implied rate is out of range")
    for _ in range(_ITERATIONS):
        mid = (low + high) / 2
        if annuity_present_value(payment, n_months, mid) > received:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def annualize(monthly_rate: float) -> dict[str, float]:
    """Nominal (rate x 12) and compounded annual versions of a monthly rate."""
    return {
        "nominal_annual": monthly_rate * 12,
        "effective_annual": (1 + monthly_rate) ** 12 - 1,
    }
