"""Compact, model-friendly versions of engine results (no month-by-month timelines)."""
from app.modules.plans.schemas import PayoffResultOut


def compact_payoff(result: PayoffResultOut) -> dict:
    return {
        "strategy": result.strategy,
        "months_to_debt_free": result.months_to_debt_free,
        "debt_free_date": result.debt_free_date.isoformat(),
        "total_paid": result.total_paid,
        "total_interest": result.total_interest,
        "order_of_debt_ids": result.order,
    }
