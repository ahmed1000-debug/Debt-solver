"""Validate incoming API data and define the outgoing JSON shapes."""
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

DebtType = Literal["bnpl", "card", "loan", "store"]
Money = Annotated[float, Field(ge=0, le=999999999999.99, multiple_of=0.01, allow_inf_nan=False)]
PositiveMoney = Annotated[float, Field(gt=0, le=999999999999.99, multiple_of=0.01, allow_inf_nan=False)]


class DebtIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    lender: str = Field(min_length=1, max_length=200)
    type: DebtType
    original_amount: PositiveMoney
    balance: Money
    monthly_payment: PositiveMoney
    total_months: int = Field(gt=0)
    months_left: int = Field(ge=0)
    fees_total: Money = 0
    early_settlement_fee: Money = 0
    next_due_date: date

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="after")
    def check_months(self):
        if self.months_left > self.total_months:
            raise ValueError("months_left cannot exceed total_months")
        if self.balance > 0 and self.months_left == 0:
            raise ValueError("A remaining balance requires at least one month left")
        if self.balance == 0 and self.months_left != 0:
            raise ValueError("A zero balance must have zero months left")
        return self


class DebtOut(DebtIn):
    id: int
    user_id: int
    status: Literal["active", "paid"]

    model_config = ConfigDict(from_attributes=True)


class PaymentIn(BaseModel):
    amount: PositiveMoney
    paid_on: date


class ScheduleItem(BaseModel):
    debt_id: int
    debt_name: str
    due_date: date
    amount: Money
    overdue: bool
