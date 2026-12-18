"""Three fictional debt scenarios used for demos (all money in EGP)."""
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.modules.debts.schemas import DebtIn
from app.modules.debts.service import create_debt, list_debts


# Tuple layout: name, lender, type, principal, balance, installment,
# original months, months left, fees, early settlement fee.
PERSONAS = {
    "mixed": [
        ("Phone", "Valu", "bnpl", 12000, 8000, 1000, 12, 8, 500, 0),
        ("Laptop", "Contact", "bnpl", 18000, 12000, 2000, 9, 6, 700, 0),
        ("Furniture", "Souhoola", "bnpl", 9000, 4500, 750, 12, 6, 300, 0),
        ("Credit card", "CIB", "card", 8000, 4000, 1000, 8, 4, 250, 0),
    ],
    "loan": [
        ("Personal loan", "Banque Misr", "loan", 60000, 45000, 2500, 24, 18, 1500, 500),
    ],
    "high_dti": [
        ("Home appliances", "AMAN", "bnpl", 24000, 18000, 3000, 8, 6, 800, 0),
        ("Credit card", "CIB", "card", 20000, 15000, 2500, 8, 6, 600, 0),
        ("Personal loan", "Banque Misr", "loan", 72000, 60000, 5000, 15, 12, 1200, 600),
    ],
}


def seed_debts(db: Session, user_id: int, persona: str = "mixed"):
    """Add the selected persona only to a user who has no existing debts.

    Asmah's run_seed should first create/reset the demo user and profile.
    The high_dti persona needs a matching low-income demo profile.
    """
    if persona not in PERSONAS:
        raise ValueError(f"Unknown persona: {persona}. Choose {', '.join(PERSONAS)}.")
    if list_debts(db, user_id):
        return []
    debts = []
    for i, row in enumerate(PERSONAS[persona]):
        name, lender, type_, original, balance, monthly, total, left, fees, early = row
        debt = DebtIn(
            name=name, lender=lender, type=type_, original_amount=original,
            balance=balance, monthly_payment=monthly, total_months=total,
            months_left=left, fees_total=fees, early_settlement_fee=early,
            next_due_date=date.today() + timedelta(days=7 + 5 * i),
        )
        debts.append(create_debt(db, user_id, debt))
    return debts


def seed_demo_debts(db: Session, user_id: int):
    """Entry point expected by Asmah's existing run_seed.py."""
    return seed_debts(db, user_id, "mixed")
