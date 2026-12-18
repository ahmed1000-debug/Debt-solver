"""Business logic shared by the REST API, plans and AI advisor."""

from app.core.errors import AppError
from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Debt, Payment
from .schemas import DebtIn, PaymentIn
from .schedule import already_paid, installment_amount, money, next_month


def list_debts(db: Session, user_id: int) -> list[Debt]:
    return list(db.scalars(select(Debt).where(Debt.user_id == user_id).order_by(Debt.id)))


def get_debt(db: Session, user_id: int, debt_id: int, lock: bool = False) -> Debt:
    query = select(Debt).where(Debt.id == debt_id, Debt.user_id == user_id)
    if lock:
        query = query.with_for_update()
    debt = db.scalar(query)
    if debt is None:
        # The same error is returned for missing and other users' debts.
        raise AppError(404, "not_found", "Debt not found")
    return debt


def create_debt(db: Session, user_id: int, data: DebtIn) -> Debt:
    debt = Debt(user_id=user_id, **data.model_dump(),
                status="paid" if data.balance == 0 else "active")
    db.add(debt)
    db.commit()
    db.refresh(debt)
    return debt


def update_debt(db: Session, user_id: int, debt_id: int, data: DebtIn) -> Debt:
    debt = get_debt(db, user_id, debt_id, lock=True)
    for field, value in data.model_dump().items():
        setattr(debt, field, value)
    debt.status = "paid" if data.balance == 0 else "active"
    db.commit()
    db.refresh(debt)
    return debt


def delete_debt(db: Session, user_id: int, debt_id: int) -> None:
    debt = get_debt(db, user_id, debt_id, lock=True)
    db.delete(debt)
    db.commit()


def add_payment(db: Session, user_id: int, debt_id: int, data: PaymentIn) -> Debt:
    debt = get_debt(db, user_id, debt_id, lock=True)
    amount = money(data.amount)
    balance = money(debt.balance)
    if debt.status == "paid" or amount > balance:
        raise AppError(400, "invalid_payment", "Payment exceeds the remaining balance")

    # Apply the payment to the oldest outstanding installment first.
    # Split larger payments into records for the installments they cover.
    while amount > 0:
        due = debt.next_due_date
        required = installment_amount(balance, money(debt.monthly_payment),
                                      debt.months_left, already_paid(debt, due))
        if required == 0:
            # Can occur if a debt was manually edited after a partial payment.
            debt.months_left -= 1
            debt.next_due_date = next_month(due)
            continue
        part = min(amount, required)
        db.add(Payment(debt=debt, amount=part, due_date=due, paid_on=data.paid_on))
        balance -= part
        amount -= part
        if part == required:
            debt.months_left -= 1
            if balance > 0:
                debt.next_due_date = next_month(due)

    debt.balance = balance
    if balance == 0:
        debt.months_left = 0
        debt.status = "paid"
    db.commit()
    db.refresh(debt)
    return debt
