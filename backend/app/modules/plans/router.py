from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.modules.plans.schemas import (
    EarlySettlementIn, EarlySettlementOut, StrategiesIn, StrategiesOut,
    SummaryOut, WhatIfIn, WhatIfOut,
)
from app.modules.plans.service import PlanService

router = APIRouter(prefix="/plans", tags=["plans"])


def get_plan_service(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return PlanService(db, user.id)


@router.get("/summary", response_model=SummaryOut)
def summary(plans: PlanService = Depends(get_plan_service)):
    return plans.summary()


@router.post("/strategies", response_model=StrategiesOut)
def strategies(data: StrategiesIn, plans: PlanService = Depends(get_plan_service)):
    return plans.strategies(data.extra_monthly, data.goal)


@router.post("/what-if", response_model=WhatIfOut)
def what_if(data: WhatIfIn, plans: PlanService = Depends(get_plan_service)):
    return plans.what_if(data.extra_monthly, data.income_drop_pct, data.goal)


@router.post("/early-settlement", response_model=EarlySettlementOut)
def early_settlement(data: EarlySettlementIn, plans: PlanService = Depends(get_plan_service)):
    return plans.early_settlement(data.debt_id)
