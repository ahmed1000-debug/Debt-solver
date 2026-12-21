"""Small helpers shared by several engine files."""
from calendar import monthrange
from datetime import date


def add_months(day: date, months: int) -> date:
    """Move a date forward by whole months, clamping to the end of short months."""
    index = day.month - 1 + months
    year, month = day.year + index // 12, index % 12 + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))


def round_money(value: float) -> float:
    return round(value, 2)
