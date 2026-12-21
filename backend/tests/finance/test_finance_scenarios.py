from datetime import date

import pytest

from app.modules.finance import (
    FinanceError, ProfileInput, simulate_missed_payments, stress_test,
)
from finance_factories import make_debt, one_percent_debt

START = date(2026, 1, 15)


def test_missed_payment_adds_interest_and_fee():
    # Hand check (1%/month, payment 507.5124): skip month 1 -> principal 1010, fee 50.
    # Month 2 leaves 512.59, month 3 leaves 10.20, month 4 pays the last 10.30.
    result = simulate_missed_payments(one_percent_debt(), 1, 50, START)
    assert (result.baseline_months, result.scenario_months) == (2, 4)
    assert result.extra_months == 2
    assert result.baseline_total == pytest.approx(1015.02, abs=0.01)
    assert result.scenario_total == pytest.approx(1075.33, abs=0.01)
    assert result.extra_cost == pytest.approx(60.30, abs=0.01)
    assert result.new_debt_free_date == date(2026, 5, 15)


def test_zero_skips_changes_nothing():
    result = simulate_missed_payments(one_percent_debt(), 0, 50, START)
    assert result.extra_cost == 0.0 and result.extra_months == 0


def test_missed_payment_rejects_bad_input():
    with pytest.raises(FinanceError):
        simulate_missed_payments(one_percent_debt(), -1, 0)
    with pytest.raises(FinanceError):
        simulate_missed_payments(make_debt(balance=0, months_left=0), 1, 0)


def profile():
    return ProfileInput(monthly_income=10000, monthly_essentials=5000)


def test_income_drop_removes_the_extra_payment_first():
    debts = [make_debt(monthly_payment=1000, balance=6000)]
    result = stress_test(profile(), debts, income_drop_pct=10, extra_monthly=1500, start=START)
    # Lost income 1000 comes out of the 1500 extra: 500 left, still affordable.
    assert result.scenario.extra_monthly == 500
    assert result.affordable is True
    assert result.delta_months >= 0


def test_deep_income_drop_creates_a_shortfall():
    debts = [make_debt(monthly_payment=1000, balance=6000)]
    result = stress_test(profile(), debts, income_drop_pct=50, start=START)
    # Income 5000 - essentials 5000 - installments 1000 = -1000.
    assert result.monthly_shortfall == 1000.0
    assert result.affordable is False


def test_invalid_drop_is_rejected():
    with pytest.raises(FinanceError):
        stress_test(profile(), [make_debt()], income_drop_pct=120)
