"""Everything a tool may use while it runs, scoped to one user and one conversation."""
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.modules.advisor.models import Proposal
from app.modules.advisor.proposals import ProposalService
from app.modules.plans.service import PlanService


@dataclass
class ToolContext:
    db: Session
    user_id: int
    goal: str
    conversation_id: int
    plans: PlanService
    proposals: ProposalService
    new_proposals: list[dict] = field(default_factory=list)

    def propose(self, kind: str, payload: dict, preview: dict) -> Proposal:
        proposal = self.proposals.create(self.conversation_id, kind, payload, preview)
        self.new_proposals.append(self.proposals.to_event(proposal))
        return proposal
