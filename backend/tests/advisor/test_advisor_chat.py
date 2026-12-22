"""End-to-end chat turns with a scripted model: streaming, tools, guardrails, ownership."""
import pytest

from advisor_helpers import answer_text, parse_sse, register, seed_user
from app.modules.advisor.llm.fake import call_tools, say
from app.modules.advisor.router import get_llm_client
from app.main import app


def chat(client, headers, message, **extra):
    response = client.post("/advisor/chat", json={"message": message, **extra}, headers=headers)
    assert response.status_code == 200, response.text
    return parse_sse(response.text)


@pytest.fixture()
def user(client):
    return seed_user(client)


def test_plain_answer_streams_without_tools_or_disclaimer(client, user, use_llm):
    _, headers, _ = user
    use_llm([say("Hello! Tell me about your debts and I will help.")])
    events = chat(client, headers, "hi")
    names = [name for name, _ in events]
    assert names[-1] == "done" and "tool" not in names
    assert answer_text(events) == "Hello! Tell me about your debts and I will help."
    assert events[-1][1]["conversation_id"] > 0


def test_tool_turn_uses_tool_numbers_and_adds_the_disclaimer(client, user, use_llm):
    _, headers, _ = user
    use_llm([call_tools(("get_financial_summary", {})),
             say("Your free cash flow is 7000 EGP a month.")])
    events = chat(client, headers, "How am I doing?")
    assert ("tool", {"name": "get_financial_summary"}) in events
    text = answer_text(events)
    assert "7000" in text and "not a licensed financial advisor" in text


def test_history_is_stored_and_replayed(client, user, use_llm):
    _, headers, _ = user
    use_llm([say("First answer.")])
    conversation_id = chat(client, headers, "first question")[-1][1]["conversation_id"]
    llm = use_llm([say("Second answer.")])
    chat(client, headers, "second question", conversation_id=conversation_id)
    replayed = llm.requests[0]["messages"]
    assert [m["role"] for m in replayed] == ["system", "user", "assistant", "user"]
    stored = client.get(f"/advisor/conversations/{conversation_id}", headers=headers).json()
    assert [m["role"] for m in stored] == ["user", "assistant", "user", "assistant"]
    assert stored[1]["content"] == "First answer."


def test_invented_number_triggers_one_retry(client, user, use_llm):
    _, headers, _ = user
    llm = use_llm([call_tools(("get_financial_summary", {})),
                   say("You have 99999 EGP free every month."),
                   say("Your free cash flow is 7000 EGP a month.")])
    text = answer_text(chat(client, headers, "How much is free?"))
    assert "99999" not in text and "7000" in text
    assert "no tool returned" in llm.requests[2]["messages"][-1]["content"]


def test_two_invented_answers_fall_back_to_verified_facts(client, user, use_llm):
    _, headers, _ = user
    use_llm([call_tools(("get_financial_summary", {})),
             say("You have 99999 EGP free."), say("Really, 88888 EGP free."), say("Still 77777 EGP.")])
    text = answer_text(chat(client, headers, "How much is free?"))
    assert "99999" not in text and "88888" not in text
    assert "summary.free_cash_flow: 7000" in text


def test_numbers_the_user_mentions_are_allowed(client, user, use_llm):
    _, headers, _ = user
    use_llm([call_tools(("get_financial_summary", {})),
             say("Earning 20000 a month, your free cash flow today is 7000.")])
    text = answer_text(chat(client, headers, "If I earned 20000, would that help?"))
    assert "20000" in text and "not a licensed" in text


def test_goal_and_language_shape_the_system_prompt(client, user, use_llm):
    _, headers, _ = user
    llm = use_llm([say("تمام.")])
    chat(client, headers, "عندي قسط", goal="fastest")
    prompt = llm.requests[0]["messages"][0]["content"]
    assert "FASTEST" in prompt and "Egyptian" in prompt


def test_tool_loop_is_capped_and_forces_an_answer(client, user, use_llm):
    _, headers, _ = user
    llm = use_llm([call_tools(("list_debts", {}))] * 6 + [say("Here is what I found.")])
    events = chat(client, headers, "loop")
    assert "Here is what I found." in answer_text(events)
    assert llm.requests[-1]["tools"] is None


def test_model_failure_is_reported_as_an_error_event(client, user, use_llm):
    _, headers, _ = user
    use_llm([])
    events = chat(client, headers, "hi")
    assert events[0][0] == "error" and events[-1][0] == "done"


def test_conversation_list_is_newest_first_titled_and_private(client, user, use_llm):
    _, headers, _ = user
    for question in ("first question", "second question " + "x" * 80):
        use_llm([say("Hi.")])
        chat(client, headers, question)
    titles = [c["title"] for c in client.get("/advisor/conversations", headers=headers).json()]
    assert titles[0].startswith("second question") and len(titles[0]) == 60
    assert titles[1] == "first question"
    _, other = register(client, "viewer@example.com")
    assert client.get("/advisor/conversations", headers=other).json() == []


def test_conversations_are_private(client, user, use_llm):
    _, headers, _ = user
    use_llm([say("Hi.")])
    conversation_id = chat(client, headers, "hi")[-1][1]["conversation_id"]
    _, other = register(client, "other@example.com")
    assert client.get(f"/advisor/conversations/{conversation_id}", headers=other).status_code == 404
    use_llm([say("Hi.")])
    response = client.post("/advisor/chat", headers=other,
                           json={"message": "hi", "conversation_id": conversation_id})
    assert response.status_code == 404


def test_chat_requires_login_and_a_configured_model(client, user, monkeypatch):
    assert client.post("/advisor/chat", json={"message": "hi"}).status_code == 401
    app.dependency_overrides.pop(get_llm_client, None)
    monkeypatch.setattr("app.modules.advisor.router.settings.LLM_API_KEY", "")
    _, headers, _ = user
    response = client.post("/advisor/chat", json={"message": "hi"}, headers=headers)
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "llm_not_configured"


def test_empty_message_is_rejected(client, user, use_llm):
    _, headers, _ = user
    use_llm([])
    assert client.post("/advisor/chat", json={"message": ""}, headers=headers).status_code == 422


def test_provider_extra_content_on_tool_calls_is_echoed_back(client, user, use_llm):
    from app.modules.advisor.llm import ToolCall, ToolCallsReady
    _, headers, _ = user
    signature = {"google": {"thought_signature": "opaque"}}
    llm = use_llm([[ToolCallsReady([ToolCall("c1", "list_debts", {}, signature)])],
                   say("Done.")])
    chat(client, headers, "list them")
    echoed = llm.requests[1]["messages"][-2]["tool_calls"][0]
    assert echoed["extra_content"] == signature


def test_first_answer_names_the_chat_and_later_turns_keep_the_name(client, user, use_llm):
    _, headers, _ = user
    llm = use_llm([say("Pay the card first."), say('"Paying off my card"\nextra line')])
    events = chat(client, headers, "which debt first?")
    done = events[-1][1]
    assert done["title"] == "Paying off my card"
    listed = client.get("/advisor/conversations", headers=headers).json()
    assert listed[0]["title"] == "Paying off my card"

    use_llm([say("Sure.")])  # no title reply scripted: a second turn must not ask for one
    again = chat(client, headers, "thanks", conversation_id=done["conversation_id"])
    assert again[-1][1]["title"] is None
    assert len(llm.requests) == 2


def test_a_failed_title_falls_back_to_the_first_question(client, user, use_llm):
    _, headers, _ = user
    use_llm([say("Hello!")])  # the title call finds no scripted reply and fails
    events = chat(client, headers, "my first question")
    assert events[-1][1]["title"] is None
    assert answer_text(events) == "Hello!"
    assert client.get("/advisor/conversations", headers=headers).json()[0]["title"] == "my first question"
