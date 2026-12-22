"""Files the user attaches to a chat, turned into text the advisor can read."""
from app.modules.advisor.attachments.service import AttachmentService, attachment_context

__all__ = ["AttachmentService", "attachment_context"]
