"""Shared setup for advisor tests: sample user data, SSE parsing, tool contexts."""
import json
from datetime import date, timedelta

from app.modules.advisor.conversations import ConversationStore
from app.modules.advisor.proposals import ProposalService
from app.modules.advisor.tools import ToolContext
from app.modules.plans.service import PlanService

PROFILE = {"monthly_income": 15000, "monthly_essentials": 6000}


def debt_payload(**changes):
    payload = {
        "name": "Phone", "lender": "Valu", "type": "bnpl", "original_amount": 12000,
        "balance": 8000, "monthly_payment": 1000, "total_months": 12, "months_left": 8,
        "fees_total": 500, "early_settlement_fee": 0,
        "next_due_date": (date.today() + timedelta(days=5)).isoformat(),
    }
    payload.update(changes)
    return payload


def register(client, email="advisor@example.com"):
    body = client.post("/auth/register", json={
        "email": email, "password": "secret123", "name": "Advisor Test"}).json()
    return body["user"]["id"], {"Authorization": f"Bearer {body['access_token']}"}


def seed_user(client, email="advisor@example.com"):
    """A user with a profile and two debts (card id is the second one)."""
    user_id, headers = register(client, email)
    client.put("/profile", json=PROFILE, headers=headers)
    debt_ids = []
    for debt in (debt_payload(), debt_payload(
            name="Card", lender="CIB", type="card", original_amount=8000, balance=4000,
            monthly_payment=1000, total_months=8, months_left=4, fees_total=250)):
        debt_ids.append(client.post("/debts", json=debt, headers=headers).json()["id"])
    return user_id, headers, debt_ids


def make_context(db, user_id, goal="cheapest") -> ToolContext:
    conversation = ConversationStore(db, user_id).get_or_create(None)
    return ToolContext(
        db=db, user_id=user_id, goal=goal, conversation_id=conversation.id,
        plans=PlanService(db, user_id), proposals=ProposalService(db, user_id),
    )


def parse_sse(text: str) -> list[tuple[str, dict]]:
    events = []
    for block in text.strip().split("\n\n"):
        name_line, data_line = block.split("\n")
        events.append((name_line.removeprefix("event: "),
                       json.loads(data_line.removeprefix("data: "))))
    return events


def answer_text(events) -> str:
    return "".join(data["text"] for name, data in events if name == "token")
