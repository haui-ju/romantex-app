import logging

from fastapi.testclient import TestClient

from app.assistant.memory import checkpointer
from app.common.settings import ServerSettings
from app.main import create_app

UNREACHABLE = "postgresql://app:clave-secreta@127.0.0.1:1/romantex"


def test_with_the_database_down_the_server_starts_without_memory_and_never_logs_the_password(caplog, monkeypatch):
    monkeypatch.setattr(checkpointer, "OPEN_TIMEOUT_SECONDS", 0.3)
    settings = ServerSettings(
        _env_file=None,  # type: ignore[call-arg]
        OPENAI_API_KEY="sk-prueba",
        ROUTER_MODEL="modelo-r",
        ANSWER_MODEL="modelo-x",
        DATABASE_URL_APP=UNREACHABLE,
    )
    app = create_app(settings)
    with caplog.at_level(logging.WARNING, logger="app"), TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert app.state.agent is not None
    assert "Sin memoria de la conversación" in caplog.text
    assert "clave-secreta" not in caplog.text and "sk-prueba" not in caplog.text
