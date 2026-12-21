"""Request and response shapes of /advisor."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ChatIn(BaseModel):
    conversation_id: int | None = None
    message: str = Field(min_length=1, max_length=4000)
    language: Literal["ar", "en"] | None = Field(
        default=None, description="Defaults to the language of the message")
    goal: Literal["cheapest", "fastest"] | None = Field(
        default=None, description="Overrides the profile goal for this message")


class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    role: Literal["user", "assistant"]
    content: str
    created_at: datetime
