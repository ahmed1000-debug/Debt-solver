"""Turn a confirmed proposal into a real change, through the owning module's service."""
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.modules.debts import service as debts_service
from app.modules.debts.schemas import DebtIn, DebtOut
from app.modules.profile import service as profile_service
from app.modules.profile.schemas import ProfileIn


@dataclass(frozen=True)
class AppliedChange:
    """What confirming produced; `body` is the JSON returned to the client."""

    body: dict


def _add_debt(db: Session, user_id: int, payload: dict) -> AppliedChange:
    debt = debts_service.create_debt(db, user_id, DebtIn(**payload["data"]))
    return AppliedChange(DebtOut.model_validate(debt).model_dump(mode="json"))


def _update_debt(db: Session, user_id: int, payload: dict) -> AppliedChange:
    debt = debts_service.update_debt(db, user_id, payload["debt_id"], DebtIn(**payload["data"]))
    return AppliedChange(DebtOut.model_validate(debt).model_dump(mode="json"))


def _remove_debt(db: Session, user_id: int, payload: dict) -> AppliedChange:
    debts_service.delete_debt(db, user_id, payload["debt_id"])
    return AppliedChange({"removed_debt_id": payload["debt_id"]})


def _update_profile(db: Session, user_id: int, payload: dict) -> AppliedChange:
    profile = profile_service.upsert_profile(db, user_id, ProfileIn(**payload["data"]))
    return AppliedChange(profile.model_dump(mode="json"))


_APPLIERS = {
    "add_debt": _add_debt,
    "update_debt": _update_debt,
    "remove_debt": _remove_debt,
    "update_profile": _update_profile,
}


def apply_proposal(db: Session, user_id: int, kind: str, payload: dict) -> AppliedChange:
    try:
        applier = _APPLIERS[kind]
    except KeyError:
        raise AppError(400, "unknown_proposal", f"Unknown proposal kind: {kind}") from None
    return applier(db, user_id, payload)
