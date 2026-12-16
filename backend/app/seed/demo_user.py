from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.core.deps import DEMO_USER_ID
from app.core.security import hash_password
from app.modules.auth.models import User
from app.modules.profile.models import Profile

DEMO_EMAIL = "demo@debtsolver.local"
DEMO_PASSWORD = "demo1234"


def seed_demo_user(db: Session) -> User:
    """Create or reset the demo user (id 1) with a realistic Cairo profile.

    Id 1 matters: while AUTH_DISABLED=true, get_current_user returns id 1.
    """
    user = db.get(User, DEMO_USER_ID)
    if user is not None and user.email != DEMO_EMAIL:
        raise RuntimeError(
            f"User id {DEMO_USER_ID} exists with another email ({user.email}). "
            "Reset the database (docker compose down -v) and seed again."
        )
    if user is None:
        other = db.scalar(select(User).where(User.email == DEMO_EMAIL))
        if other is not None:
            raise RuntimeError("Demo email is used by a user that is not id 1. Reset the database.")
        user = User(id=DEMO_USER_ID, email=DEMO_EMAIL, password_hash="", name="")
        db.add(user)

    user.password_hash = hash_password(DEMO_PASSWORD)
    user.name = "Demo User"
    user.language = "ar"
    db.flush()

    profile = db.get(Profile, DEMO_USER_ID)
    if profile is None:
        profile = Profile(user_id=DEMO_USER_ID)
        db.add(profile)
    profile.monthly_income = 18000  # EGP per month
    profile.monthly_essentials = 7500  # rent, food, transport, bills
    profile.currency = "EGP"
    profile.onboarding_done = True

    # We inserted id 1 by hand, so move the Postgres id counter past it.
    if db.bind is not None and db.bind.dialect.name == "postgresql":
        db.execute(text(
            "SELECT setval(pg_get_serial_sequence('users', 'id'), "
            "(SELECT MAX(id) FROM users))"
        ))
    db.commit()
    db.refresh(user)
    return user
