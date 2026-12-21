from datetime import date

import pytest

from app.modules.finance import FinanceError, compare_strategies, simulate_payoff
from finance_factories import make_debt

START = date(2026, 1, 15)


def small_and_large_debts():
    small = make_debt(id=1, balance=1000, monthly_payment=500, months_left=2,
                      total_months=2, original_amount=1000)
    large = make_debt(id=2, balance=3000, monthly_payment=500, months_left=6,
                      total_months=6, original_amount=3000)
    return [small, large]


def test_freed_installments_roll_onto_the_next_debt():
    # Hand check: budget 1000/month. Months 1-2 pay 500+500 (the small debt ends in
    # month 2, leaving 2000). From month 3 its freed 500 joins the large debt's own 500:
    # 2000 -> 1000 -> 0, so 4 months and 4000 paid instead of 6 months.
    result = simulate_payoff(small_and_large_debts(), 0, "avalanche", START)
    assert result.months_to_debt_free == 4
    assert result.total_paid == 4000.0
    assert result.total_interest == 0.0
    assert result.order == [1, 2]
    assert result.debt_free_date == date(2026, 5, 15)
    assert [p.total_balance for p in result.timeline] == [4000, 3000, 2000, 1000, 0]


def test_extra_money_shortens_the_plan():
    base = simulate_payoff(small_and_large_debts(), 0, "snowball", START)
    faster = simulate_payoff(small_and_large_debts(), 500, "snowball", START)
    assert faster.months_to_debt_free < base.months_to_debt_free


def test_no_active_debts_is_debt_free_now():
    result = simulate_payoff([make_debt(balance=0, months_left=0)], 0, "avalanche", START)
    assert result.months_to_debt_free == 0
    assert result.debt_free_date == START
    assert result.total_paid == 0.0


def test_negative_extra_is_rejected():
    with pytest.raises(FinanceError):
        simulate_payoff([make_debt()], -1, "avalanche", START)


def costly_and_cheap_debts():
    costly = make_debt(id=1, balance=12000, monthly_payment=1000, months_left=12,
                       total_months=12, original_amount=9000, fees_total=0)
    cheap = make_debt(id=2, balance=3000, monthly_payment=500, months_left=6,
                      total_months=6, original_amount=3000)
    return [costly, cheap]


def test_avalanche_targets_the_highest_rate_and_costs_less():
    debts = costly_and_cheap_debts()
    avalanche = simulate_payoff(debts, 1000, "avalanche", START)
    snowball = simulate_payoff(debts, 1000, "snowball", START)
    assert avalanche.total_paid < snowball.total_paid


def test_recommendation_follows_the_goal():
    comparison = compare_strategies(costly_and_cheap_debts(), 1000, "cheapest", START)
    assert comparison.recommended == "avalanche"
    assert comparison.best is comparison.avalanche


def test_tie_prefers_snowball():
    # Zero-rate debts make both strategies identical.
    comparison = compare_strategies(small_and_large_debts(), 0, "cheapest", START)
    assert comparison.avalanche.total_paid == comparison.snowball.total_paid
    assert comparison.recommended == "snowball"


def test_early_settlement_fee_is_charged_when_a_debt_is_closed_early():
    debt = make_debt(balance=2000, monthly_payment=500, months_left=4, total_months=4,
                     original_amount=2000, early_settlement_fee=100)
    result = simulate_payoff([debt], 2000, "avalanche", START)
    # Month 1: 500 scheduled, then the 1500 left plus the 100 fee is cleared from the
    # 2000 spare: 500 + 1500 + 100 = 2100 paid.
    assert result.months_to_debt_free == 1
    assert result.total_paid == 2100.0
