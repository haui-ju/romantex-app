import logging

import pytest
from langchain_core.messages import HumanMessage

from app.assistant.agent.factory import build_agent
from app.assistant.agent.model import FAKE_REPLY
from app.assistant.behavior.reader import load_behavior
from app.common.settings import ServerSettings


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


def test_builds_the_agent_with_key_and_both_models():
    configured = settings(OPENAI_API_KEY="sk-prueba", ROUTER_MODEL="modelo-r", ANSWER_MODEL="modelo-x")
    assert build_agent(configured, load_behavior()) is not None


def test_without_anything_there_is_no_agent():
    assert build_agent(settings(), load_behavior()) is None


@pytest.mark.parametrize(("present", "missing"), [("ANSWER_MODEL", "ROUTER_MODEL"), ("ROUTER_MODEL", "ANSWER_MODEL")])
def test_a_missing_model_is_named_and_the_key_never_logged(caplog, present, missing):
    with caplog.at_level(logging.WARNING, logger="app"):
        assert build_agent(settings(OPENAI_API_KEY="sk-prueba", **{present: "modelo"}), load_behavior()) is None
    assert missing in caplog.text
    assert "sk-prueba" not in caplog.text


@pytest.mark.anyio
async def test_the_fake_llm_answers_its_fixed_text_without_key_and_warns(caplog):
    behavior = load_behavior()
    with caplog.at_level(logging.WARNING, logger="app"):
        agent = build_agent(settings(FAKE_LLM=True), behavior)
    assert agent is not None and "FAKE_LLM" in caplog.text
    result = await agent.ainvoke({"messages": [HumanMessage("hola")]})
    assert result["messages"][-1].content == FAKE_REPLY
