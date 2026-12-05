import pytest

from app.common.errors import InvalidSettings
from app.common.settings import ServerSettings, load_settings


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    for name in ("CORS_ORIGIN", "LOG_LEVEL"):
        monkeypatch.delenv(name, raising=False)


def test_defaults_without_environment_or_file():
    settings = ServerSettings(_env_file=None)  # type: ignore[call-arg]  # pyright no ve este argumento de BaseSettings
    assert settings.cors_origin == "http://localhost:3000"
    assert settings.log_level == "INFO"


def test_environment_wins_over_file(monkeypatch, tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("CORS_ORIGIN=http://archivo\nLOG_LEVEL=ERROR\nOPENAI_API_KEY=ignorada\n")
    monkeypatch.setenv("CORS_ORIGIN", "http://entorno")
    settings = ServerSettings(_env_file=env_file)  # type: ignore[call-arg]
    assert settings.cors_origin == "http://entorno"
    assert settings.log_level == "ERROR"


def test_invalid_log_level_names_the_variable(monkeypatch):
    monkeypatch.setenv("LOG_LEVEL", "RUIDOSO")
    with pytest.raises(InvalidSettings, match="LOG_LEVEL"):
        load_settings()


AGENT_VARIABLES = (
    "OPENAI_API_KEY", "ANSWER_MODEL", "ROUTER_MODEL", "FAKE_LLM",
    "LANGSMITH_TRACING", "LANGSMITH_API_KEY", "LANGSMITH_PROJECT",
)  # fmt: skip


def test_agent_defaults_are_off_and_empty(monkeypatch):
    for name in AGENT_VARIABLES:
        monkeypatch.delenv(name, raising=False)
    settings = ServerSettings(_env_file=None)  # type: ignore[call-arg]
    assert settings.fake_llm is False
    assert settings.langsmith_tracing is False
    assert settings.openai_api_key.get_secret_value() == ""
    assert settings.answer_model == ""
    assert settings.router_model == ""
    assert settings.langsmith_project == "romantex"


def test_agent_variables_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-secreto")
    monkeypatch.setenv("ANSWER_MODEL", "modelo-x")
    monkeypatch.setenv("ROUTER_MODEL", "modelo-r")
    monkeypatch.setenv("FAKE_LLM", "true")
    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    settings = ServerSettings(_env_file=None)  # type: ignore[call-arg]
    assert settings.openai_api_key.get_secret_value() == "sk-secreto"
    assert (settings.answer_model, settings.fake_llm, settings.langsmith_tracing) == ("modelo-x", True, True)
    assert settings.router_model == "modelo-r"


def test_keys_do_not_appear_in_repr(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-secreto")
    monkeypatch.setenv("LANGSMITH_API_KEY", "ls-secreto")
    text = repr(ServerSettings(_env_file=None))  # type: ignore[call-arg]
    assert "sk-secreto" not in text
    assert "ls-secreto" not in text


def test_the_sql_reader_url_is_optional_and_hidden(monkeypatch):
    monkeypatch.delenv("DATABASE_URL_SQL_LECTOR", raising=False)
    assert ServerSettings(_env_file=None).sql_reader_database_url.get_secret_value() == ""  # type: ignore[call-arg]
    monkeypatch.setenv("DATABASE_URL_SQL_LECTOR", "postgresql://sql_lector:clave-secreta@host/base")
    assert "clave-secreta" not in repr(ServerSettings(_env_file=None))  # type: ignore[call-arg]


CATALOG_VARIABLES = ("SQL_MODEL", "EMBEDDING_MODEL", "DATABASE_URL_APP")


def test_the_catalog_variables_are_optional_and_hide_the_password(monkeypatch):
    for name in CATALOG_VARIABLES:
        monkeypatch.delenv(name, raising=False)
    empty = ServerSettings(_env_file=None)  # type: ignore[call-arg]
    assert (empty.sql_model, empty.embedding_model, empty.app_database_url.get_secret_value()) == ("", "", "")
    monkeypatch.setenv("DATABASE_URL_APP", "postgresql://app:clave-secreta@host/base")
    assert "clave-secreta" not in repr(ServerSettings(_env_file=None))  # type: ignore[call-arg]


def test_the_whatsapp_number_is_empty_by_default_and_accepts_digits(monkeypatch):
    assert ServerSettings(_env_file=None).whatsapp_number == ""  # type: ignore[call-arg]
    monkeypatch.setenv("WHATSAPP_NUMBER", "51999888777")
    assert load_settings().whatsapp_number == "51999888777"


@pytest.mark.parametrize("value", ["+51 999 888 777", "51-999", "1234567", "1" * 16, "abc"])
def test_an_invalid_whatsapp_number_names_the_variable(monkeypatch, value):
    monkeypatch.setenv("WHATSAPP_NUMBER", value)
    with pytest.raises(InvalidSettings, match="WHATSAPP_NUMBER"):
        load_settings()
