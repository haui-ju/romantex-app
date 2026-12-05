import logging

import pytest
from langchain_core.messages import HumanMessage

from app.assistant.agent.factory import build_agent
from app.assistant.behavior.reader import load_behavior
from app.assistant.classifier.models import Intent
from app.common.settings import ServerSettings


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


def test_builds_the_agent_with_key_and_router_model():
    assert build_agent(settings(OPENAI_API_KEY="sk-prueba", ROUTER_MODEL="modelo-r"), load_behavior()) is not None


def test_without_anything_there_is_no_agent():
    assert build_agent(settings(), load_behavior()) is None


def test_without_the_router_model_it_names_it_and_never_logs_the_key(caplog):
    with caplog.at_level(logging.WARNING, logger="app"):
        assert build_agent(settings(OPENAI_API_KEY="sk-prueba", ANSWER_MODEL="modelo-x"), load_behavior()) is None
    assert "ROUTER_MODEL" in caplog.text
    assert "sk-prueba" not in caplog.text


@pytest.mark.anyio
async def test_the_fake_llm_answers_as_a_data_query_without_key_and_warns(caplog):
    behavior = load_behavior()
    with caplog.at_level(logging.WARNING, logger="app"):
        agent = build_agent(settings(FAKE_LLM=True), behavior)
    assert agent is not None and "FAKE_LLM" in caplog.text
    result = await agent.ainvoke({"messages": [HumanMessage("hola")]})
    assert result["messages"][-1].content == behavior.policy.messages.placeholder_replies[Intent.DATA_QUERY]
