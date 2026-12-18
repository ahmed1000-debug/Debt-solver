"""Integration tests using Asmah's shared client, auth and database fixtures."""
from datetime import date, timedelta

import pytest
from sqlalchemy import select

from app.modules.debts.models import Payment
from app.modules.debts.schedule import next_month
from app.seed.demo_debts import PERSONAS, seed_debts, seed_demo_debts


def sample_debt(**changes):
    result = {
        "name": "Demo phone", "lender": "Valu", "type": "bnpl",
        "original_amount": 6000, "balance": 6000, "monthly_payment": 1000,
        "total_months": 6, "months_left": 6,
        "fees_total": 0, "early_settlement_fee": 0,
        "next_due_date": (date.today() + timedelta(days=5)).isoformat(),
    }
    result.update(changes)
    return result


def register_user(client, email):
    response = client.post("/auth/register", json={
        "email": email, "password": "secret123", "name": "Demo Test User",
    })
    assert response.status_code == 201
    data = response.json()
    return data["user"]["id"], {"Authorization": f"Bearer {data['access_token']}"}


def test_crud(client, auth_header):
    response = client.post("/debts", json=sample_debt(), headers=auth_header)
    assert response.status_code == 201
    debt = response.json()
    assert debt["user_id"] > 0 and debt["status"] == "active"
    debt_id = debt["id"]
    assert client.get("/debts", headers=auth_header).json() == [debt]
    assert client.get(f"/debts/{debt_id}", headers=auth_header).json() == debt
    updated = client.put(f"/debts/{debt_id}", json=sample_debt(name="New name"), headers=auth_header)
    assert updated.status_code == 200 and updated.json()["name"] == "New name"
    assert client.delete(f"/debts/{debt_id}", headers=auth_header).status_code == 204
    missing = client.get(f"/debts/{debt_id}", headers=auth_header)
    assert missing.status_code == 404
    assert missing.json() == {"error": {"code": "not_found", "message": "Debt not found"}}


def test_user_isolation(client, auth_header):
    debt_id = client.post("/debts", json=sample_debt(), headers=auth_header).json()["id"]
    _, other_headers = register_user(client, "other@example.com")
    assert client.get("/debts", headers=other_headers).json() == []
    assert client.get("/debts/schedule", headers=other_headers).json() == []
    assert client.get(f"/debts/{debt_id}", headers=other_headers).status_code == 404
    assert client.put(f"/debts/{debt_id}", json=sample_debt(), headers=other_headers).status_code == 404
    assert client.delete(f"/debts/{debt_id}", headers=other_headers).status_code == 404
    assert client.post(f"/debts/{debt_id}/payments", json={
        "amount": 1000, "paid_on": date.today().isoformat(),
    }, headers=other_headers).status_code == 404
    assert client.get(f"/debts/{debt_id}", headers=auth_header).json()["balance"] == 6000
    assert client.get("/debts").status_code == 401


@pytest.mark.parametrize("changes", [
    {"balance": -1}, {"months_left": 7}, {"monthly_payment": 0},
    {"type": "invalid"}, {"months_left": 0}, {"balance": 100.123},
])
def test_debt_validation(client, auth_header, changes):
    response = client.post("/debts", json=sample_debt(**changes), headers=auth_header)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_full_payment(client, auth_header, db):
    original = client.post("/debts", json=sample_debt(), headers=auth_header).json()
    response = client.post(f"/debts/{original['id']}/payments", json={
        "amount": 1000, "paid_on": date.today().isoformat(),
    }, headers=auth_header)
    assert response.status_code == 200
    updated = response.json()
    assert updated["balance"] == 5000 and updated["months_left"] == 5
    assert updated["next_due_date"] == next_month(date.fromisoformat(original["next_due_date"])).isoformat()
    record = db.scalar(select(Payment))
    assert record.amount == 1000 and record.due_date.isoformat() == original["next_due_date"]


def test_partial_and_multiple_payments(client, auth_header):
    debt_id = client.post("/debts", json=sample_debt(), headers=auth_header).json()["id"]
    def pay(amount):
        return client.post(f"/debts/{debt_id}/payments", json={
            "amount": amount, "paid_on": date.today().isoformat(),
        }, headers=auth_header).json()
    first = pay(400)
    assert first["balance"] == 5600 and first["months_left"] == 6
    assert client.get("/debts/schedule", headers=auth_header).json()[0]["amount"] == 600
    second = pay(1600)
    assert second["balance"] == 4000 and second["months_left"] == 4
    final = pay(4000)
    assert final["balance"] == 0 and final["months_left"] == 0
    assert final["status"] == "paid"
    assert client.get("/debts/schedule", headers=auth_header).json() == []


def test_invalid_payments(client, auth_header):
    debt_id = client.post("/debts", json=sample_debt(), headers=auth_header).json()["id"]
    for amount, code in [(0, 422), (-10, 422), (6001, 400), (0.001, 422)]:
        response = client.post(f"/debts/{debt_id}/payments", json={
            "amount": amount, "paid_on": date.today().isoformat(),
        }, headers=auth_header)
        assert response.status_code == code
    assert client.get(f"/debts/{debt_id}", headers=auth_header).json()["balance"] == 6000


def test_schedule_overdue_and_future(client, auth_header):
    client.post("/debts", json=sample_debt(next_due_date=(date.today()-timedelta(days=1)).isoformat()), headers=auth_header)
    client.post("/debts", json=sample_debt(name="Far away", next_due_date=(date.today()+timedelta(days=90)).isoformat()), headers=auth_header)
    response = client.get("/debts/schedule?days=60", headers=auth_header)
    assert response.status_code == 200
    items = response.json()
    assert items[0]["overdue"] is True
    assert all(item["debt_name"] == "Demo phone" for item in items)
    assert items[-1]["overdue"] is False
    assert all(date.fromisoformat(item["due_date"]) <= date.today()+timedelta(days=60) for item in items)


def test_final_installment_and_deletion(client, auth_header, db):
    debt_id = client.post("/debts", json=sample_debt(balance=1500, months_left=1), headers=auth_header).json()["id"]
    assert client.get("/debts/schedule", headers=auth_header).json()[0]["amount"] == 1500
    final = client.post(f"/debts/{debt_id}/payments", json={
        "amount": 1500, "paid_on": date.today().isoformat(),
    }, headers=auth_header)
    assert final.json()["status"] == "paid"
    assert client.delete(f"/debts/{debt_id}", headers=auth_header).status_code == 204
    assert db.scalar(select(Payment)) is None


def test_month_end():
    assert next_month(date(2024, 1, 31)) == date(2024, 2, 29)
    assert next_month(date(2025, 12, 31)) == date(2026, 1, 31)


def test_seed_personas(client, db):
    assert len(PERSONAS) == 3
    for persona in PERSONAS:
        user_id, _ = register_user(client, f"{persona}@example.com")
        if persona == "mixed":
            created = seed_demo_debts(db, user_id)
        else:
            created = seed_debts(db, user_id, persona)
        assert len(created) == len(PERSONAS[persona])
        assert seed_debts(db, user_id, persona) == []
