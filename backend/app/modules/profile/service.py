from sqlalchemy.orm import Session

from app.modules.profile.models import Profile
from app.modules.profile.schemas import ProfileIn, ProfileOut


def get_profile(db: Session, user_id: int) -> Profile | None:
    """Other modules (plans, advisor) import this. Returns None if not set up yet."""
    return db.get(Profile, user_id)


def get_profile_or_default(db: Session, user_id: int) -> ProfileOut:
    profile = get_profile(db, user_id)
    if profile is None:
        return ProfileOut(monthly_income=0, monthly_essentials=0, currency="EGP",
                          onboarding_done=False)
    return ProfileOut.model_validate(profile)


def upsert_profile(db: Session, user_id: int, data: ProfileIn) -> ProfileOut:
    profile = get_profile(db, user_id)
    if profile is None:
        profile = Profile(user_id=user_id)
        db.add(profile)
    profile.monthly_income = data.monthly_income
    profile.monthly_essentials = data.monthly_essentials
    profile.goal = data.goal
    profile.onboarding_done = data.onboarding_done
    db.commit()
    db.refresh(profile)
    return ProfileOut.model_validate(profile)
