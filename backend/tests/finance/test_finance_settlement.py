import pytest

from app.modules.finance import early_settlement
from finance_factories import make_debt, one_percent_debt


def test_settling_with_a_big_fee_is_not_worth_it():
    # Principal owed is exactly 1000 (1% loan); remaining installments total 1015.02.
    result = early_settlement(one_percent_debt(early_settlement_fee=20))
    assert result.payoff_now == pytest.approx(1020.0, abs=0.01)
    assert result.remaining_scheduled == pytest.approx(1015.02, abs=0.01)
    assert result.savings == pytest.approx(-4.98, abs=0.01)
    assert result.worth_it is False


def test_settling_with_a_small_fee_saves_money():
    result = early_settlement(one_percent_debt(early_settlement_fee=5))
    assert result.payoff_now == pytest.approx(1005.0, abs=0.01)
    assert result.savings == pytest.approx(10.02, abs=0.01)
    assert result.worth_it is True


def test_zero_rate_debt_never_saves_anything():
    assert early_settlement(make_debt()).worth_it is False


def test_paid_debt_has_nothing_to_settle():
    result = early_settlement(make_debt(balance=0, months_left=0))
    assert (result.payoff_now, result.savings, result.worth_it) == (0.0, 0.0, False)
