"""Database tables owned by the debts module."""
from sqlalchemy import Column, Date, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from app.core.db import Base


class Debt(Base):
    __tablename__ = "debts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    lender = Column(String(200), nullable=False)
    type = Column(String(20), nullable=False)
    original_amount = Column(Numeric(14, 2), nullable=False)
    balance = Column(Numeric(14, 2), nullable=False)
    monthly_payment = Column(Numeric(14, 2), nullable=False)
    total_months = Column(Integer, nullable=False)
    months_left = Column(Integer, nullable=False)
    fees_total = Column(Numeric(14, 2), nullable=False, default=0)
    early_settlement_fee = Column(Numeric(14, 2), nullable=False, default=0)
    next_due_date = Column(Date, nullable=False)
    status = Column(String(10), nullable=False, default="active")

    payments = relationship("Payment", cascade="all, delete-orphan", back_populates="debt")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True)
    debt_id = Column(Integer, ForeignKey("debts.id"), nullable=False, index=True)
    amount = Column(Numeric(14, 2), nullable=False)
    due_date = Column(Date, nullable=False)
    paid_on = Column(Date, nullable=False)

    debt = relationship("Debt", back_populates="payments")
