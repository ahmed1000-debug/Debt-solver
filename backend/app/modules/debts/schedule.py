"""Monthly installment dates and upcoming/overdue amounts."""
from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal

from .schemas import ScheduleItem


def money(value) -> Decimal:
    """Avoid floating-point rounding when doing payment arithmetic."""
    return Decimal(str(value)).quantize(Decimal("0.01"))


def next_month(day: date) -> date:
    """Advance one month, clamping dates such as January 31 to February's end."""
    year = day.year + (day.month == 12)
    month = day.month % 12 + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))


def already_paid(debt, due_date: date) -> Decimal:
    """Total already allocated to this installment by partial payments."""
    return sum(
        (money(p.amount) for p in debt.payments if p.due_date == due_date),
        Decimal("0.00"),
    )


def installment_amount(balance: Decimal, monthly_payment: Decimal,
                       months_left: int, partial_paid: Decimal) -> Decimal:
    """Remaining amount due; the final installment clears the remaining balance."""
    if months_left == 1:
        return balance
    return min(balance, max(Decimal("0.00"), monthly_payment - partial_paid))


def build_schedule(debts, days: int = 60, today: date | None = None) -> list[ScheduleItem]:
    today = today or date.today()
    end = today + timedelta(days=days)
    items = []
    for debt in debts:
        if debt.status != "active":
            continue
        due = debt.next_due_date
        remaining = money(debt.balance)
        for months_left in range(debt.months_left, 0, -1):
            if due > end or remaining <= 0:
                break
            amount = installment_amount(
                remaining, money(debt.monthly_payment), months_left,
                already_paid(debt, due),
            )
            if amount > 0:
                items.append(ScheduleItem(
                    debt_id=debt.id, debt_name=debt.name, due_date=due,
                    amount=float(amount), overdue=due < today,
                ))
                remaining -= amount
            due = next_month(due)
    return sorted(items, key=lambda item: (item.due_date, item.debt_id))
