from contextlib import nullcontext

import pytest

from .support import database_env

KEYS = ("admin", "carga", "app", "sql_lector")


@pytest.fixture()
def clean_environment(monkeypatch, tmp_path):
    """Sin variables DB_* heredadas y con un infra/local/.env de mentira que cada prueba rellena."""
    for name in ("DB_HOST", "DB_PORT", *(f"DB_{key.upper()}_{kind}" for key in KEYS for kind in ("USER", "PASSWORD"))):
        monkeypatch.delenv(name, raising=False)
    infra_env = tmp_path / ".env"
    monkeypatch.setattr(database_env, "INFRA_ENV", infra_env)
    # Sin servidor real: la conexión de comprobación siempre responde.
    monkeypatch.setattr(database_env.psycopg, "connect", lambda *args, **kwargs: nullcontext())
    return infra_env


def _write_infra_env(path, host: str = "10.0.0.1", suffix: str = "archivo") -> None:
    lines = [f"DB_{key.upper()}_PASSWORD={key}-{suffix}" for key in KEYS]
    path.write_text("\n".join([f"DB_HOST={host}", "DB_PORT=5499", *lines]) + "\n")


def test_detect_server_uses_infra_env_when_no_environment(clean_environment):
    _write_infra_env(clean_environment)
    server = database_env.detect_server()
    assert server is not None
    assert (server.host, server.port) == ("10.0.0.1", "5499")
    assert server.passwords["app"] == "app-archivo"


def test_detect_server_prefers_environment_over_infra_env(clean_environment, monkeypatch):
    _write_infra_env(clean_environment)
    monkeypatch.setenv("DB_HOST", "127.0.0.1")
    monkeypatch.setenv("DB_APP_PASSWORD", "app-entorno")
    server = database_env.detect_server()
    assert server is not None
    assert server.host == "127.0.0.1"
    assert server.passwords["app"] == "app-entorno"
    assert server.passwords["carga"] == "carga-archivo"  # lo que el entorno no define sale del archivo


def test_detect_server_works_with_environment_only(clean_environment, monkeypatch):
    for key in KEYS:
        monkeypatch.setenv(f"DB_{key.upper()}_PASSWORD", f"{key}-entorno")
    server = database_env.detect_server()
    assert server is not None
    assert (server.host, server.port) == ("127.0.0.1", "5432")
    assert server.users["sql_lector"] == "sql_lector"


def test_detect_server_returns_none_when_a_password_is_missing(clean_environment, monkeypatch):
    for key in KEYS[:-1]:
        monkeypatch.setenv(f"DB_{key.upper()}_PASSWORD", "x")
    assert database_env.detect_server() is None
