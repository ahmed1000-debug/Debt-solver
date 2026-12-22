"""Request and response shapes of /advisor."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ChatIn(BaseModel):
    conversation_id: int | None = None
    message: str = Field(min_length=1, max_length=4000)
    attachment_ids: list[int] = Field(default_factory=list, description="Files uploaded with /advisor/attachments")
    language: Literal["ar", "en"] | None = Field(
        default=None, description="Defaults to the language of the message")
    goal: Literal["cheapest", "fastest"] | None = Field(
        default=None, description="Overrides the profile goal for this message")


class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime


class AttachmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    kind: Literal["pdf", "word", "excel", "image", "text"]


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    role: Literal["user", "assistant"]
    content: str
    created_at: datetime
    attachments: list[AttachmentOut] = []
