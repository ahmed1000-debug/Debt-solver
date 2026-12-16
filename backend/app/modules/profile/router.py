from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.modules.profile import service
from app.modules.profile.schemas import ProfileIn, ProfileOut

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=ProfileOut)
def read_profile(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return service.get_profile_or_default(db, user.id)


@router.put("", response_model=ProfileOut)
def save_profile(data: ProfileIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return service.upsert_profile(db, user.id, data)
