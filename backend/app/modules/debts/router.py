"""REST endpoints used by the frontend debt screens and dashboard."""
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from . import service
from .schedule import build_schedule
from .schemas import DebtIn, DebtOut, PaymentIn, ScheduleItem

router = APIRouter(prefix="/debts", tags=["debts"])


@router.get("", response_model=list[DebtOut])
def list_debts(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.list_debts(db, user.id)


@router.post("", response_model=DebtOut, status_code=201)
def create_debt(data: DebtIn, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.create_debt(db, user.id, data)


# A fixed path must be registered before the dynamic /{debt_id} path.
@router.get("/schedule", response_model=list[ScheduleItem])
def get_schedule(days: int = Query(60, ge=0, le=3650),
                 db: Session = Depends(get_db), user=Depends(get_current_user)):
    return build_schedule(service.list_debts(db, user.id), days)


@router.get("/{debt_id}", response_model=DebtOut)
def get_debt(debt_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.get_debt(db, user.id, debt_id)


@router.put("/{debt_id}", response_model=DebtOut)
def update_debt(debt_id: int, data: DebtIn, db: Session = Depends(get_db),
                user=Depends(get_current_user)):
    return service.update_debt(db, user.id, debt_id, data)


@router.delete("/{debt_id}", status_code=204)
def delete_debt(debt_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    service.delete_debt(db, user.id, debt_id)
    return Response(status_code=204)


@router.post("/{debt_id}/payments", response_model=DebtOut)
def add_payment(debt_id: int, data: PaymentIn, db: Session = Depends(get_db),
                user=Depends(get_current_user)):
    return service.add_payment(db, user.id, debt_id, data)
