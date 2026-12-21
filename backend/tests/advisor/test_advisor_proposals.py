"""Human-in-the-loop: AI proposals change nothing until the user confirms."""
import pytest

from advisor_helpers import parse_sse, register, seed_user
from app.modules.advisor.llm.fake import call_tools, say

NEW_DEBT = {"name": "Laptop", "lender": "Contact", "type": "bnpl", "original_amount": 18000,
            "balance": 12000, "monthly_payment": 2000, "total_months": 9, "months_left": 6,
            "next_due_date": "2030-01-01"}


@pytest.fixture()
def user(client):
    return seed_user(client)


def propose(client, headers, use_llm, tool, arguments):
    use_llm([call_tools((tool, arguments)), say("I prepared a proposal for you to confirm.")])
    response = client.post("/advisor/chat", json={"message": "do it"}, headers=headers)
    events = parse_sse(response.text)
    proposals = [data for name, data in events if name == "proposal"]
    assert len(proposals) == 1
    return proposals[0]


def debt_names(client, headers):
    return [d["name"] for d in client.get("/debts", headers=headers).json()]


def test_add_debt_is_applied_only_after_confirm(client, user, use_llm):
    _, headers, _ = user
    proposal = propose(client, headers, use_llm, "propose_add_debt", NEW_DEBT)
    assert proposal["kind"] == "add_debt"
    assert proposal["payload"]["data"]["name"] == "Laptop"
    assert set(proposal["summary"]) == {"before", "after"}
    assert "Laptop" not in debt_names(client, headers)

    response = client.post(f"/advisor/proposals/{proposal['id']}/confirm", headers=headers)
    assert response.status_code == 200 and response.json()["name"] == "Laptop"
    assert "Laptop" in debt_names(client, headers)


def test_reject_discards_the_proposal(client, user, use_llm):
    _, headers, _ = user
    proposal = propose(client, headers, use_llm, "propose_add_debt", NEW_DEBT)
    assert client.post(f"/advisor/proposals/{proposal['id']}/reject", headers=headers).status_code == 204
    assert "Laptop" not in debt_names(client, headers)
    again = client.post(f"/advisor/proposals/{proposal['id']}/confirm", headers=headers)
    assert again.status_code == 409 and again.json()["error"]["code"] == "proposal_not_pending"


def test_a_proposal_cannot_be_confirmed_twice(client, user, use_llm):
    _, headers, _ = user
    proposal = propose(client, headers, use_llm, "propose_add_debt", NEW_DEBT)
    url = f"/advisor/proposals/{proposal['id']}/confirm"
    assert client.post(url, headers=headers).status_code == 200
    assert client.post(url, headers=headers).status_code == 409
    assert debt_names(client, headers).count("Laptop") == 1


def test_update_debt_confirm_changes_only_the_named_fields(client, user, use_llm):
    _, headers, ids = user
    proposal = propose(client, headers, use_llm, "propose_update_debt",
                       {"debt_id": ids[0], "monthly_payment": 500, "months_left": 8})
    client.post(f"/advisor/proposals/{proposal['id']}/confirm", headers=headers)
    debt = client.get(f"/debts/{ids[0]}", headers=headers).json()
    assert debt["monthly_payment"] == 500 and debt["lender"] == "Valu"


def test_remove_debt_confirm_deletes_it(client, user, use_llm):
    _, headers, ids = user
    proposal = propose(client, headers, use_llm, "propose_remove_debt", {"debt_id": ids[1]})
    assert client.get(f"/debts/{ids[1]}", headers=headers).status_code == 200
    response = client.post(f"/advisor/proposals/{proposal['id']}/confirm", headers=headers)
    assert response.json() == {"removed_debt_id": ids[1]}
    assert client.get(f"/debts/{ids[1]}", headers=headers).status_code == 404


def test_profile_proposal_updates_income_and_goal(client, user, use_llm):
    _, headers, _ = user
    proposal = propose(client, headers, use_llm, "propose_update_profile",
                       {"monthly_income": 22000, "goal": "fastest"})
    body = client.post(f"/advisor/proposals/{proposal['id']}/confirm", headers=headers).json()
    assert body["monthly_income"] == 22000 and body["goal"] == "fastest"
    assert client.get("/profile", headers=headers).json()["monthly_essentials"] == 6000


def test_other_users_cannot_act_on_a_proposal(client, user, use_llm):
    _, headers, _ = user
    proposal = propose(client, headers, use_llm, "propose_add_debt", NEW_DEBT)
    _, other = register(client, "intruder@example.com")
    url = f"/advisor/proposals/{proposal['id']}"
    assert client.post(f"{url}/confirm", headers=other).status_code == 404
    assert client.post(f"{url}/reject", headers=other).status_code == 404
    assert client.post("/advisor/proposals/9999/confirm", headers=headers).status_code == 404


def test_confirming_a_stale_proposal_reports_the_missing_debt(client, user, use_llm):
    _, headers, ids = user
    proposal = propose(client, headers, use_llm, "propose_remove_debt", {"debt_id": ids[0]})
    client.delete(f"/debts/{ids[0]}", headers=headers)
    response = client.post(f"/advisor/proposals/{proposal['id']}/confirm", headers=headers)
    assert response.status_code == 404
