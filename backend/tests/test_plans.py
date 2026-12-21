"""/plans endpoints return the shapes in Appendix B, computed from the user's own data."""
from datetime import date, timedelta

import pytest

PROFILE = {"monthly_income": 15000, "monthly_essentials": 6000}


def debt_payload(**changes):
    payload = {
        "name": "Phone", "lender": "Valu", "type": "bnpl",
        "original_amount": 12000, "balance": 8000, "monthly_payment": 1000,
        "total_months": 12, "months_left": 8, "fees_total": 500,
        "early_settlement_fee": 0,
        "next_due_date": (date.today() + timedelta(days=5)).isoformat(),
    }
    payload.update(changes)
    return payload


@pytest.fixture()
def user_with_debts(client, auth_header):
    assert client.put("/profile", json=PROFILE, headers=auth_header).status_code == 200
    ids = []
    for debt in (
        debt_payload(),
        debt_payload(name="Card", lender="CIB", type="card", original_amount=8000,
                     balance=4000, monthly_payment=1000, total_months=8, months_left=4,
                     fees_total=250),
    ):
        response = client.post("/debts", json=debt, headers=auth_header)
        assert response.status_code == 201
        ids.append(response.json()["id"])
    return auth_header, ids


def test_summary(client, user_with_debts):
    headers, ids = user_with_debts
    body = client.get("/plans/summary", headers=headers).json()
    assert body["total_debt"] == 12000
    assert body["monthly_obligations"] == 2000
    assert body["free_cash_flow"] == 7000
    assert body["dti"] == pytest.approx(0.1333, abs=1e-4)
    assert body["risk_level"] == "low"
    assert [d["debt_id"] for d in body["per_debt"]] == ids
    phone = body["per_debt"][0]
    assert phone["total_cost"] == 12500 and phone["hidden_cost"] == 500
    assert phone["effective_monthly_rate"] > 0


def test_summary_without_profile_or_debts(client, auth_header):
    body = client.get("/plans/summary", headers=auth_header).json()
    assert body["total_debt"] == 0 and body["per_debt"] == []
    assert body["risk_level"] == "high"


def test_strategies_shape_and_goal(client, user_with_debts):
    headers, ids = user_with_debts
    body = client.post("/plans/strategies", json={"extra_monthly": 500}, headers=headers).json()
    assert body["recommended"] in ("avalanche", "snowball")
    for name in ("avalanche", "snowball"):
        result = body[name]
        assert result["strategy"] == name
        assert set(result["order"]) == set(ids)
        assert result["timeline"][0]["month"] == 0
        assert result["timeline"][-1]["total_balance"] == 0
        assert result["months_to_debt_free"] == result["timeline"][-1]["month"]
    fastest = client.post("/plans/strategies", headers=headers,
                          json={"extra_monthly": 500, "goal": "fastest"}).json()
    assert fastest["recommended"] in ("avalanche", "snowball")


def test_strategies_use_the_profile_goal_by_default(client, user_with_debts):
    headers, _ = user_with_debts
    client.put("/profile", json={**PROFILE, "goal": "fastest"}, headers=headers)
    explicit = client.post("/plans/strategies", headers=headers,
                           json={"extra_monthly": 0, "goal": "fastest"}).json()
    default = client.post("/plans/strategies", json={"extra_monthly": 0}, headers=headers).json()
    assert default["recommended"] == explicit["recommended"]


def test_strategies_validation(client, user_with_debts):
    headers, _ = user_with_debts
    assert client.post("/plans/strategies", json={"extra_monthly": -1}, headers=headers).status_code == 422
    assert client.post("/plans/strategies", json={"goal": "x"}, headers=headers).status_code == 422


def test_what_if(client, user_with_debts):
    headers, _ = user_with_debts
    body = client.post("/plans/what-if", headers=headers,
                       json={"extra_monthly": 1000, "income_drop_pct": 20}).json()
    assert set(body) == {"baseline", "scenario", "delta_months", "delta_cost",
                         "monthly_shortfall", "affordable"}
    assert body["delta_months"] == (body["scenario"]["months_to_debt_free"]
                                    - body["baseline"]["months_to_debt_free"])
    assert body["affordable"] is True


def test_what_if_reports_a_shortfall(client, user_with_debts):
    headers, _ = user_with_debts
    body = client.post("/plans/what-if", json={"income_drop_pct": 60}, headers=headers).json()
    # Income 6000 - essentials 6000 - installments 2000.
    assert body["monthly_shortfall"] == 2000 and body["affordable"] is False


def test_early_settlement(client, user_with_debts):
    headers, ids = user_with_debts
    body = client.post("/plans/early-settlement", json={"debt_id": ids[0]}, headers=headers).json()
    assert set(body) == {"payoff_now", "remaining_scheduled", "savings", "worth_it"}
    assert body["remaining_scheduled"] == 8000


def test_early_settlement_hides_other_users_debts(client, user_with_debts):
    _, ids = user_with_debts
    other = client.post("/auth/register", json={
        "email": "other@example.com", "password": "secret123", "name": "Other"}).json()
    headers = {"Authorization": f"Bearer {other['access_token']}"}
    response = client.post("/plans/early-settlement", json={"debt_id": ids[0]}, headers=headers)
    assert response.status_code == 404
    assert client.get("/plans/summary", headers=headers).json()["total_debt"] == 0


def test_impossible_debt_terms_return_422(client, auth_header):
    client.put("/profile", json=PROFILE, headers=auth_header)
    client.post("/debts", json=debt_payload(fees_total=13000), headers=auth_header)
    response = client.get("/plans/summary", headers=auth_header)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_plan_input"


def test_plans_require_login(client):
    assert client.get("/plans/summary").status_code == 401
