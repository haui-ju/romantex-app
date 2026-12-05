import logging

import pytest
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_openai import ChatOpenAI

from app.assistant.llm import build_chat_model, build_router_model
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


def test_every_openai_client_gets_the_retries_and_the_timeout_from_the_settings():
    from app.assistant.llm import build_embeddings

    configured = settings(
        OPENAI_API_KEY="sk-prueba", ANSWER_MODEL="a", ROUTER_MODEL="r", EMBEDDING_MODEL="e",
        OPENAI_MAX_RETRIES=4, OPENAI_TIMEOUT_SECONDS=12,
    )  # fmt: skip
    clients = [build_chat_model(configured), build_router_model(configured), build_embeddings(configured)]
    for client in clients:
        assert client is not None and (client.max_retries, client.request_timeout) == (4, 12)


def test_the_defaults_are_two_retries_and_thirty_seconds():
    model = build_chat_model(settings(OPENAI_API_KEY="sk-prueba", ANSWER_MODEL="a"))
    assert model is not None and (model.max_retries, model.request_timeout) == (2, 30)


@pytest.mark.parametrize(
    "values", [{"OPENAI_MAX_RETRIES": 6}, {"OPENAI_MAX_RETRIES": -1}, {"OPENAI_TIMEOUT_SECONDS": 0}]
)
def test_out_of_range_values_are_rejected(values):
    with pytest.raises(ValueError):
        settings(**values)
