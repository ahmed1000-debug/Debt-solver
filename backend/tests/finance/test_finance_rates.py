import pytest

from app.modules.finance import FinanceError, annualize, debt_cost_breakdown, effective_monthly_rate
from finance_factories import ONE_PERCENT_PAYMENT, make_debt


def test_single_payment_rate_is_exact():
    # Receive 1000, repay 1100 one month later: exactly 10%.
    assert effective_monthly_rate(1000, 1100, 1) == pytest.approx(0.10, abs=1e-9)


def test_two_payment_rate_matches_annuity_formula():
    assert effective_monthly_rate(1000, ONE_PERCENT_PAYMENT, 2) == pytest.approx(0.01, abs=1e-6)


def test_upfront_fees_raise_the_real_rate():
    # Financed 1100 with a 100 fee: the buyer only receives 1000.
    assert effective_monthly_rate(1100, 1100, 1, upfront_fees=100) == pytest.approx(0.10, abs=1e-9)


def test_no_markup_means_zero_rate():
    assert effective_monthly_rate(12000, 1000, 12) == 0.0


@pytest.mark.parametrize("args", [(1000, 0, 6), (1000, 100, 0), (1000, 100, 6, 1000)])
def test_invalid_inputs_raise(args):
    with pytest.raises(FinanceError):
        effective_monthly_rate(*args)


def test_annualize():
    result = annualize(0.01)
    assert result["nominal_annual"] == pytest.approx(0.12)
    assert result["effective_annual"] == pytest.approx(0.126825, abs=1e-6)


def test_cost_breakdown_exposes_hidden_fees():
    # Seed "Phone": borrowed 12000, 12 x 1000 plus 500 fees.
    debt = make_debt(original_amount=12000, monthly_payment=1000, total_months=12,
                     months_left=8, balance=8000, fees_total=500)
    cost = debt_cost_breakdown(debt)
    assert cost.total_cost == 12500.0
    assert cost.hidden_cost == 500.0
    assert cost.effective_monthly_rate > 0
    assert cost.effective_annual_rate > cost.effective_monthly_rate * 12
