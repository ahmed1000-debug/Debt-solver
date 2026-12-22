"""One chat turn from start to finish: store, run the agent, stream events, store the result."""
import json
import logging
from typing import Iterator

from sqlalchemy.orm import Session

from app.modules.advisor.agent import AdvisorAgent
from app.modules.advisor.attachments import AttachmentService, attachment_context
from app.modules.advisor.conversations import ConversationStore
from app.modules.advisor.events import (
    DoneEvent, ProposalEvent, TokenEvent, ToolEvent, ToolRecord, encode_sse,
)
from app.modules.advisor.language import detect_language
from app.modules.advisor.llm import LLMClient
from app.modules.advisor.models import Message
from app.modules.advisor.prompts import build_system_prompt
from app.modules.advisor.proposals import ProposalService
from app.modules.advisor.schemas import ChatIn
from app.modules.advisor.titles import TitleWriter
from app.modules.advisor.tools import ToolContext, default_registry
from app.modules.plans.loader import load_user_data
from app.modules.plans.service import PlanService

log = logging.getLogger("debt_solver.advisor")


class AdvisorService:
    def __init__(self, db: Session, user_id: int, llm: LLMClient):
        self._db = db
        self._user_id = user_id
        self._store = ConversationStore(db, user_id)
        self._proposals = ProposalService(db, user_id)
        self._agent = AdvisorAgent(llm, default_registry())
        self._attachments = AttachmentService(db, user_id, llm)
        self._titles = TitleWriter(llm)
        self._new_title: str | None = None

    def chat(self, data: ChatIn) -> Iterator[str]:
        """Start a turn and return its Server-Sent Events: token, tool, proposal, done.

        Ownership of the conversation is checked here, before any streaming begins, so a
        bad request still gets a normal error response.
        """
        files = self._attachments.pending(data.attachment_ids)
        conversation = self._store.get_or_create(data.conversation_id)
        history = self._store.history_for_llm(conversation.id)
        message = self._store.add_message(conversation.id, "user", data.message)
        self._attachments.claim(files, message.id)
        return self._stream(conversation.id, data, history, attachment_context(files))

    def _stream(self, conversation_id: int, data: ChatIn, history: list[dict],
                files_text: str) -> Iterator[str]:
        try:
            yield from self._answer(conversation_id, data, history, files_text)
        except Exception:  # the stream is already open, so report instead of raising
            log.exception("Advisor turn failed")
            yield encode_sse("error", {"code": "advisor_failed",
                                       "message": "The assistant is unavailable right now."})
        yield encode_sse("done", {"conversation_id": conversation_id, "title": self._new_title})

    def upload(self, filename: str, data: bytes):
        return self._attachments.add(filename, data)

    def remove_upload(self, attachment_id: int) -> None:
        self._attachments.remove(attachment_id)

    def conversations(self) -> list[dict]:
        return self._store.summaries()

    def history(self, conversation_id: int) -> list[Message]:
        self._store.get(conversation_id)
        return self._store.visible_messages(conversation_id)

    def confirm(self, proposal_id: int):
        return self._proposals.confirm(proposal_id)

    def reject(self, proposal_id: int) -> None:
        self._proposals.reject(proposal_id)

    def _answer(self, conversation_id: int, data: ChatIn, history: list[dict],
                files_text: str) -> Iterator[str]:
        language = data.language or detect_language(data.message)
        goal = data.goal or load_user_data(self._db, self._user_id).goal
        ctx = ToolContext(
            db=self._db, user_id=self._user_id, goal=goal, conversation_id=conversation_id,
            plans=PlanService(self._db, self._user_id), proposals=self._proposals,
        )
        messages = [{"role": "system", "content": build_system_prompt(language, goal)},
                    *history, {"role": "user", "content": data.message + files_text}]
        known_text = [m["content"] for m in history] + [data.message + files_text]
        for event in self._agent.run(messages, ctx, language, known_text):
            if isinstance(event, TokenEvent):
                yield encode_sse("token", {"text": event.text})
            elif isinstance(event, ToolEvent):
                yield encode_sse("tool", {"name": event.name})
            elif isinstance(event, ProposalEvent):
                yield encode_sse("proposal", event.proposal)
            elif isinstance(event, DoneEvent):
                self._save_turn(conversation_id, event)
                self._name_new_chat(conversation_id, data.message, event.content)

    def _name_new_chat(self, conversation_id: int, question: str, answer: str) -> None:
        """Give a chat its title after its first answer; later turns keep it."""
        if self._store.get(conversation_id).title:
            return
        title = self._titles.write(question, answer)
        if title:
            self._store.set_title(conversation_id, title)
            self._new_title = title

    def _save_turn(self, conversation_id: int, done: DoneEvent) -> None:
        for record in done.tool_log:
            self._store.add_message(conversation_id, "tool", self._tool_content(record))
        calls = [{"name": r.name, "arguments": r.arguments} for r in done.tool_log] or None
        self._store.add_message(conversation_id, "assistant", done.content, tool_calls=calls)

    @staticmethod
    def _tool_content(record: ToolRecord) -> str:
        return json.dumps({"tool": record.name, "arguments": record.arguments,
                           "result": record.result}, ensure_ascii=False, default=str)
