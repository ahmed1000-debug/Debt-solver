"""Upload, list and attach files. Everything the advisor reads from a file is plain text."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.modules.advisor.attachments.extract import extract
from app.modules.advisor.attachments.vision import ImageReader
from app.modules.advisor.llm import LLMClient
from app.modules.advisor.models import Attachment

MAX_BYTES = 10 * 1024 * 1024
MAX_TEXT_CHARS = 20_000
MAX_PER_MESSAGE = 5


def attachment_context(files: list[Attachment]) -> str:
    """The files as tagged blocks to append to a user message (empty if none)."""
    blocks = [f'<attached_file name="{f.filename}" kind="{f.kind}">\n{f.text}\n</attached_file>'
              for f in files]
    return "\n\n" + "\n\n".join(blocks) if blocks else ""


class AttachmentService:
    def __init__(self, db: Session, user_id: int, llm: LLMClient):
        self._db = db
        self._user_id = user_id
        self._reader = ImageReader(llm)

    def add(self, filename: str, data: bytes) -> Attachment:
        if len(data) > MAX_BYTES:
            raise AppError(413, "file_too_large", "Files can be up to 10 MB")
        found = extract(filename, data)
        parts = [found.text] if found.text else []
        for image in found.images:
            mime = "image/jpeg" if found.kind == "image" else "image/png"
            parts.append(self._reader.read(image, mime))
        text = "\n\n".join(p for p in parts if p).strip()[:MAX_TEXT_CHARS]
        if not text:
            raise AppError(422, "empty_file", "Nothing readable was found in this file")
        attachment = Attachment(user_id=self._user_id, filename=filename[:255],
                                kind=found.kind, text=text)
        self._db.add(attachment)
        self._db.commit()
        return attachment

    def remove(self, attachment_id: int) -> None:
        attachment = self._owned([attachment_id])[0]
        self._db.delete(attachment)
        self._db.commit()

    def pending(self, ids: list[int]) -> list[Attachment]:
        """Uploaded-but-unsent files of this user, in the order requested."""
        if len(ids) > MAX_PER_MESSAGE:
            raise AppError(422, "too_many_files", f"Attach up to {MAX_PER_MESSAGE} files")
        return self._owned(ids)

    def claim(self, files: list[Attachment], message_id: int) -> None:
        for attachment in files:
            attachment.message_id = message_id
        self._db.commit()

    def _owned(self, ids: list[int]) -> list[Attachment]:
        rows = {a.id: a for a in self._db.scalars(
            select(Attachment).where(Attachment.id.in_(ids), Attachment.user_id == self._user_id,
                                     Attachment.message_id.is_(None)))}
        if len(rows) != len(set(ids)):
            raise AppError(404, "not_found", "Attachment not found")
        return [rows[i] for i in dict.fromkeys(ids)]
