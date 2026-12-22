from fastapi import APIRouter, Depends, File, Response, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.deps import get_current_user, get_db
from app.core.errors import AppError
from app.modules.advisor.llm import LLMClient, OpenAICompatibleClient
from app.modules.advisor.attachments.service import MAX_BYTES
from app.modules.advisor.schemas import AttachmentOut, ChatIn, ConversationOut, MessageOut
from app.modules.advisor.service import AdvisorService

router = APIRouter(prefix="/advisor", tags=["advisor"])


def get_llm_client() -> LLMClient:
    """The configured model. Tests replace this dependency with a scripted fake."""
    if not settings.LLM_API_KEY or not settings.LLM_MODEL:
        raise AppError(503, "llm_not_configured", "Set LLM_API_KEY and LLM_MODEL in .env")
    return OpenAICompatibleClient(settings.LLM_API_KEY, settings.LLM_BASE_URL, settings.LLM_MODEL)


def get_advisor_service(user=Depends(get_current_user), db: Session = Depends(get_db),
                        llm: LLMClient = Depends(get_llm_client)) -> AdvisorService:
    return AdvisorService(db, user.id, llm)


@router.post("/chat")
def chat(data: ChatIn, advisor: AdvisorService = Depends(get_advisor_service)):
    return StreamingResponse(
        advisor.chat(data), media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/attachments", response_model=AttachmentOut, status_code=201)
def upload_attachment(file: UploadFile = File(...),
                      advisor: AdvisorService = Depends(get_advisor_service)):
    # Read one byte past the limit so an oversized file is rejected without loading it all.
    return advisor.upload(file.filename or "file", file.file.read(MAX_BYTES + 1))


@router.delete("/attachments/{attachment_id}", status_code=204)
def delete_attachment(attachment_id: int, advisor: AdvisorService = Depends(get_advisor_service)):
    advisor.remove_upload(attachment_id)
    return Response(status_code=204)


@router.get("/conversations", response_model=list[ConversationOut])
def conversations(advisor: AdvisorService = Depends(get_advisor_service)):
    return advisor.conversations()


@router.get("/conversations/{conversation_id}", response_model=list[MessageOut])
def conversation(conversation_id: int, advisor: AdvisorService = Depends(get_advisor_service)):
    return advisor.history(conversation_id)


@router.post("/proposals/{proposal_id}/confirm")
def confirm_proposal(proposal_id: int, advisor: AdvisorService = Depends(get_advisor_service)):
    return advisor.confirm(proposal_id).body


@router.post("/proposals/{proposal_id}/reject", status_code=204)
def reject_proposal(proposal_id: int, advisor: AdvisorService = Depends(get_advisor_service)):
    advisor.reject(proposal_id)
    return Response(status_code=204)
