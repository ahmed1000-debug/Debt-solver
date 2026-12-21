import pytest

from app.main import app
from app.modules.advisor.llm.fake import FakeLLM
from app.modules.advisor.router import get_llm_client


@pytest.fixture()
def use_llm():
    """Install a scripted model for the advisor endpoints and return it."""
    def install(replies):
        llm = FakeLLM(replies)
        app.dependency_overrides[get_llm_client] = lambda: llm
        return llm
    return install


@pytest.fixture(autouse=True)
def no_typing_delay(monkeypatch):
    monkeypatch.setattr("app.modules.advisor.agent._CHUNK_DELAY", 0)
