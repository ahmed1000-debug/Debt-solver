"""Read-only lender information. Both routes require authentication."""
from fastapi import APIRouter, Depends

from app.core.deps import get_current_user
from app.core.errors import AppError
from . import service
from .schemas import Lender

router = APIRouter(prefix="/lenders", tags=["lenders"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[Lender])
def list_lenders():
    return service.list_lenders()


@router.get("/{id}", response_model=Lender)
def get_lender(id: str):
    lender = service.get_lender(id)
    if lender is None:
        raise AppError(404, "not_found", "Lender not found")
    return lender
