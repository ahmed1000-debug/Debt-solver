import pytest

from app.modules.finance import ProfileInput, cashflow
from finance_factories import make_debt


def profile(income=10000.0, essentials=0.0):
    return ProfileInput(monthly_income=income, monthly_essentials=essentials)


def debts_costing(monthly: float):
    return [make_debt(monthly_payment=monthly, balance=monthly * 6)]


@pytest.mark.parametrize("monthly, expected", [
    (2900, "low"), (3000, "medium"), (5000, "medium"), (5001, "high"),
])
def test_dti_thresholds(monthly, expected):
    assert cashflow(profile(), debts_costing(monthly)).risk_level == expected


def test_summary_numbers():
    result = cashflow(profile(income=10000, essentials=4000), debts_costing(2000))
    assert result.monthly_obligations == 2000.0
    assert result.free_cash_flow == 4000.0
    assert result.dti == 0.2
    assert result.total_debt == 12000.0


def test_negative_free_cash_flow_is_high_risk_even_with_low_dti():
    result = cashflow(profile(income=10000, essentials=9000), debts_costing(2000))
    assert result.dti == 0.2
    assert result.free_cash_flow == -1000.0
    assert result.risk_level == "high"


def test_paid_debts_are_ignored():
    paid = make_debt(balance=0, months_left=0)
    assert cashflow(profile(), [paid]).monthly_obligations == 0.0


def test_zero_income_is_high_risk():
    assert cashflow(profile(income=0), debts_costing(100)).risk_level == "high"
