"""Stored chats: who owns them and what was said."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.modules.advisor.models import Conversation, Message

HISTORY_LIMIT = 30  # most recent messages replayed to the model


class ConversationStore:
    def __init__(self, db: Session, user_id: int):
        self._db = db
        self._user_id = user_id

    def get_or_create(self, conversation_id: int | None) -> Conversation:
        if conversation_id is None:
            conversation = Conversation(user_id=self._user_id)
            self._db.add(conversation)
            self._db.commit()
            return conversation
        return self.get(conversation_id)

    def get(self, conversation_id: int) -> Conversation:
        conversation = self._db.get(Conversation, conversation_id)
        if conversation is None or conversation.user_id != self._user_id:
            raise AppError(404, "not_found", "Conversation not found")
        return conversation

    def add_message(self, conversation_id: int, role: str, content: str,
                    tool_calls: list | None = None) -> Message:
        message = Message(conversation_id=conversation_id, role=role, content=content,
                          tool_calls=tool_calls)
        self._db.add(message)
        self._db.commit()
        return message

    def visible_messages(self, conversation_id: int) -> list[Message]:
        """User and assistant messages in order (tool runs are kept but not shown)."""
        query = (select(Message)
                 .where(Message.conversation_id == conversation_id,
                        Message.role.in_(("user", "assistant")))
                 .order_by(Message.id))
        return list(self._db.scalars(query))

    def history_for_llm(self, conversation_id: int) -> list[dict]:
        recent = self.visible_messages(conversation_id)[-HISTORY_LIMIT:]
        return [{"role": m.role, "content": m.content} for m in recent]
