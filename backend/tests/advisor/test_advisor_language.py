"""The reply language follows what the user asks for and what the model actually wrote."""
import pytest

from advisor_helpers import answer_text, parse_sse, seed_user
from app.modules.advisor.llm.fake import call_tools, say
from app.modules.advisor.prompts import build_system_prompt


@pytest.fixture()
def headers(client):
    return seed_user(client)[1]


def chat(client, headers, message):
    return parse_sse(client.post("/advisor/chat", json={"message": message},
                                 headers=headers).text)


def test_prompt_lets_an_explicit_language_request_win():
    prompt = build_system_prompt("en", "cheapest")
    assert "Default to English" in prompt
    assert "answer me in Arabic" in prompt and "until they ask to change" in prompt
    assert "Egyptian" in prompt  # the Arabic style rules are always present


def test_disclaimer_follows_the_answer_language_not_the_question(client, headers, use_llm):
    use_llm([call_tools(("get_financial_summary", {})),
             say("التدفق النقدي الحر بتاعك 7000 جنيه في الشهر.")])
    text = answer_text(chat(client, headers, "How am I doing? Answer me in Arabic."))
    assert "7000" in text
    assert "مستشارًا ماليًا مرخصًا" in text
    assert "licensed financial advisor" not in text


def test_disclaimer_stays_english_for_an_english_answer_to_an_arabic_question(
        client, headers, use_llm):
    use_llm([call_tools(("get_financial_summary", {})),
             say("Your free cash flow is 7000 EGP a month.")])
    text = answer_text(chat(client, headers, "عايز الرد بالإنجليزي، حالتي إيه؟"))
    assert "licensed financial advisor" in text and "مرخصًا" not in text


def test_fallback_uses_the_language_of_the_rejected_answer(client, headers, use_llm):
    use_llm([call_tools(("get_financial_summary", {})),
             say("عندك 99999 جنيه فاضلين."), say("برضه 88888 جنيه."), say("لسه 77777 جنيه.")])
    text = answer_text(chat(client, headers, "Tell me my free cash, in Arabic please"))
    assert "مقدرتش أتأكد" in text
    assert "summary.free_cash_flow: 7000" in text
