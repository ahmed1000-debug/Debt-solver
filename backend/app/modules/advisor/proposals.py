"""Create, confirm and reject AI-proposed changes. Only a confirm ever writes data."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.modules.advisor.appliers import AppliedChange, apply_proposal
from app.modules.advisor.models import Conversation, Proposal

_PREVIEW_KEY = "preview"


class ProposalService:
    def __init__(self, db: Session, user_id: int):
        self._db = db
        self._user_id = user_id

    def create(self, conversation_id: int, kind: str, payload: dict, preview: dict) -> Proposal:
        proposal = Proposal(conversation_id=conversation_id, kind=kind,
                            payload={**payload, _PREVIEW_KEY: preview})
        self._db.add(proposal)
        self._db.commit()
        self._db.refresh(proposal)
        return proposal

    def confirm(self, proposal_id: int) -> AppliedChange:
        proposal = self._get_pending(proposal_id)
        change = apply_proposal(self._db, self._user_id, proposal.kind, self._data(proposal))
        proposal.status = "confirmed"
        self._db.commit()
        return change

    def reject(self, proposal_id: int) -> None:
        proposal = self._get_pending(proposal_id)
        proposal.status = "rejected"
        self._db.commit()

    @staticmethod
    def to_event(proposal: Proposal) -> dict:
        """The proposal as the chat stream and the UI card show it."""
        payload = {k: v for k, v in proposal.payload.items() if k != _PREVIEW_KEY}
        return {"id": proposal.id, "kind": proposal.kind, "payload": payload,
                "summary": proposal.payload.get(_PREVIEW_KEY)}

    @staticmethod
    def _data(proposal: Proposal) -> dict:
        return {k: v for k, v in proposal.payload.items() if k != _PREVIEW_KEY}

    def _get_pending(self, proposal_id: int) -> Proposal:
        # Locked so two simultaneous confirms cannot both apply the same change.
        proposal = self._db.scalar(
            select(Proposal).where(Proposal.id == proposal_id).with_for_update())
        owner = self._db.get(Conversation, proposal.conversation_id) if proposal else None
        if proposal is None or owner is None or owner.user_id != self._user_id:
            raise AppError(404, "not_found", "Proposal not found")
        if proposal.status != "pending":
            raise AppError(409, "proposal_not_pending", f"Proposal is already {proposal.status}")
        return proposal
