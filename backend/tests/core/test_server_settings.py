import pytest

from app.core.errors import InvalidSettings
from app.core.settings import ServerSettings, load_settings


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
