import logging

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_openai import ChatOpenAI

from app.assistant.agent.model import build_chat_model, build_router_model
from app.common.settings import ServerSettings


def settings(**values: object) -> ServerSettings:
    return ServerSettings(_env_file=None, **values)  # type: ignore[call-arg]


def test_fake_llm_gives_the_fake_model_and_warns(caplog):
    with caplog.at_level(logging.WARNING, logger="app"):
        model = build_chat_model(settings(FAKE_LLM=True))
    assert isinstance(model, FakeListChatModel)
    assert "FAKE_LLM" in caplog.text


def test_real_model_needs_key_and_model_name():
    model = build_chat_model(settings(OPENAI_API_KEY="sk-prueba", ANSWER_MODEL="modelo-x"))
    assert isinstance(model, ChatOpenAI)
    assert model.model_name == "modelo-x"


def test_missing_configuration_gives_none_and_never_logs_the_key(caplog):
    with caplog.at_level(logging.WARNING, logger="app"):
        assert build_chat_model(settings(OPENAI_API_KEY="sk-prueba")) is None
    assert "ANSWER_MODEL" in caplog.text
    assert "sk-prueba" not in caplog.text


def test_nothing_set_gives_none():
    assert build_chat_model(settings()) is None


def test_router_model_uses_its_own_variable_not_the_answer_model():
    model = build_router_model(settings(OPENAI_API_KEY="sk-prueba", ANSWER_MODEL="modelo-x", ROUTER_MODEL="modelo-r"))
    assert isinstance(model, ChatOpenAI)
    assert model.model_name == "modelo-r"


def test_router_model_needs_its_name_and_never_logs_the_key(caplog):
    with caplog.at_level(logging.WARNING, logger="app"):
        assert build_router_model(settings(OPENAI_API_KEY="sk-prueba", ANSWER_MODEL="modelo-x")) is None
    assert "ROUTER_MODEL" in caplog.text
    assert "sk-prueba" not in caplog.text


def test_router_model_is_none_with_the_fake_llm():
    # El modelo falso no sabe producir salida estructurada: sin clasificador.
    assert build_router_model(settings(FAKE_LLM=True, OPENAI_API_KEY="sk-prueba", ROUTER_MODEL="modelo-r")) is None
