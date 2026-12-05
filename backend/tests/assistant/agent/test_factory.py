import logging

import pytest
from langchain_core.messages import HumanMessage

from app.assistant.agent.factory import build_agent
from app.assistant.agent.model import FAKE_REPLY
from app.assistant.behavior.reader import load_behavior
from app.assistant.text_to_sql.factory import build_catalog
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


CATALOG = {
    "OPENAI_API_KEY": "sk-prueba",
    "SQL_MODEL": "modelo-sql",
    "EMBEDDING_MODEL": "modelo-e",
    "DATABASE_URL_APP": "postgresql://app:clave-secreta@host/base",
    "DATABASE_URL_SQL_LECTOR": "postgresql://sql_lector:clave-secreta@host/base",
}


def test_the_catalog_needs_every_variable():
    assert build_catalog(settings(**CATALOG), load_behavior()) is not None


@pytest.mark.parametrize("missing", list(CATALOG))
def test_a_missing_catalog_variable_is_named_without_values(caplog, missing):
    values = {name: value for name, value in CATALOG.items() if name != missing}
    with caplog.at_level(logging.WARNING, logger="app"):
        assert build_catalog(settings(**values), load_behavior()) is None
    assert missing in caplog.text
    assert "clave-secreta" not in caplog.text and "sk-prueba" not in caplog.text


def test_the_fake_llm_has_no_catalog():
    assert build_catalog(settings(FAKE_LLM=True, **CATALOG), load_behavior()) is None
