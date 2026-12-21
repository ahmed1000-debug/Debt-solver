"""Each tool returns correct numbers from the real engine, and propose tools save nothing."""
import pytest
from sqlalchemy import func, select

from advisor_helpers import make_context, seed_user
from app.modules.advisor.models import Proposal
from app.modules.advisor.tools import default_registry
from app.modules.debts.models import Debt


@pytest.fixture()
def env(client, db):
    user_id, headers, debt_ids = seed_user(client)
    return db, user_id, debt_ids, make_context(db, user_id), default_registry()


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


def test_all_tool_schemas_are_plain_json_schema():
    for schema in default_registry().schemas():
        function = schema["function"]
        assert schema["type"] == "function" and function["description"]
        assert function["parameters"]["type"] == "object"
        text = str(function["parameters"])
        assert "anyOf" not in text and "title" not in text and "$defs" not in text


def test_summary_tool(env):
    _, _, _, ctx, registry = env
    result = registry.execute("get_financial_summary", {}, ctx)
    assert result["profile"]["monthly_income"] == 15000
    assert result["summary"]["free_cash_flow"] == 7000
    assert result["summary"]["total_debt"] == 12000


def test_list_debts_tool(env):
    _, _, debt_ids, ctx, registry = env
    debts = registry.execute("list_debts", {}, ctx)["debts"]
    assert [d["id"] for d in debts] == debt_ids


def test_compare_strategies_is_compact_and_follows_goal(env):
    _, _, _, ctx, registry = env
    result = registry.execute("compare_strategies", {"extra_monthly": 500, "goal": "fastest"}, ctx)
    assert result["goal"] == "fastest"
    assert "timeline" not in result["avalanche"]
    assert result["recommended"] in ("avalanche", "snowball")


def test_what_if_tool(env):
    _, _, _, ctx, registry = env
    result = registry.execute("what_if", {"income_drop_pct": 60}, ctx)
    assert result["monthly_shortfall"] == 2000 and result["affordable"] is False


def test_effective_rate_tool(env):
    _, _, _, ctx, registry = env
    result = registry.execute("effective_rate", {
        "amount_financed": 1000, "payment": 1100, "n_months": 1}, ctx)
    assert result["effective_monthly_rate"] == pytest.approx(0.1, abs=1e-9)
    assert result["hidden_cost"] == 100


def test_early_settlement_and_missed_payment_tools(env):
    _, _, debt_ids, ctx, registry = env
    settle = registry.execute("early_settlement", {"debt_id": debt_ids[0]}, ctx)
    assert settle["remaining_scheduled"] == 8000
    missed = registry.execute("simulate_missed_payments", {
        "debt_id": debt_ids[0], "months_skipped": 1, "late_fee": 100}, ctx)
    assert missed["extra_cost"] >= 100 and missed["extra_months"] >= 0


def test_lender_lookup_keeps_unknowns_as_null(env):
    _, _, _, ctx, registry = env
    matches = registry.execute("lookup_lender", {"query": "valu"}, ctx)["matches"]
    assert matches and matches[0]["id"] == "valu"
    assert matches[0]["admin_fee_pct"] is None
    assert registry.execute("lookup_lender", {"query": "nobody"}, ctx) == {"matches": []}


def test_errors_are_returned_to_the_model_not_raised(env):
    _, _, _, ctx, registry = env
    assert registry.execute("early_settlement", {"debt_id": 999}, ctx) == {"error": "Debt not found"}
    assert "error" in registry.execute("early_settlement", {}, ctx)
    assert "error" in registry.execute("what_if", {"income_drop_pct": 500}, ctx)
    assert registry.execute("hack_the_planet", {}, ctx) == {"error": "Unknown tool: hack_the_planet"}


def new_debt(**changes):
    args = {"name": "Laptop", "lender": "Contact", "type": "bnpl", "original_amount": 18000,
            "balance": 12000, "monthly_payment": 2000, "total_months": 9, "months_left": 6,
            "next_due_date": "2030-01-01"}
    args.update(changes)
    return args


def test_propose_add_debt_saves_nothing_and_previews_the_effect(env):
    db, _, _, ctx, registry = env
    result = registry.execute("propose_add_debt", new_debt(), ctx)
    assert result["status"] == "awaiting_user_confirmation"
    assert count(db, Debt) == 2 and count(db, Proposal) == 1
    before, after = result["preview"]["before"], result["preview"]["after"]
    assert after["monthly_obligations"] == before["monthly_obligations"] + 2000
    assert len(ctx.new_proposals) == 1 and ctx.new_proposals[0]["kind"] == "add_debt"


def test_invalid_proposal_creates_no_proposal(env):
    db, _, _, ctx, registry = env
    result = registry.execute("propose_add_debt", new_debt(months_left=20), ctx)
    assert "months_left" in result["error"]
    assert count(db, Proposal) == 0


def test_propose_update_merges_with_the_existing_debt(env):
    db, _, debt_ids, ctx, registry = env
    result = registry.execute("propose_update_debt",
                              {"debt_id": debt_ids[0], "monthly_payment": 500}, ctx)
    assert result["change"]["data"]["monthly_payment"] == 500
    assert result["change"]["data"]["lender"] == "Valu"
    assert db.get(Debt, debt_ids[0]).monthly_payment == 1000


def test_propose_remove_and_profile(env):
    db, _, debt_ids, ctx, registry = env
    removal = registry.execute("propose_remove_debt", {"debt_id": debt_ids[1]}, ctx)
    assert removal["change"]["data"]["name"] == "Card"
    assert removal["preview"]["after"]["monthly_obligations"] == 1000
    profile = registry.execute("propose_update_profile", {"monthly_income": 20000}, ctx)
    assert profile["change"]["monthly_income"] == 20000
    assert profile["change"]["monthly_essentials"] == 6000
    assert count(db, Debt) == 2
