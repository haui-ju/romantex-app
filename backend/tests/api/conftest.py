import pytest
from fastapi.testclient import TestClient

from app.common.settings import ServerSettings
from app.main import create_app

ALLOWED_ORIGIN = "http://localhost:3000"


@pytest.fixture()
def client() -> TestClient:
    """Servidor de prueba con configuración fija: no lee el .env ni necesita base ni OpenAI."""
    # FAKE_LLM explícito: las pruebas nunca dependen del entorno de quien las ejecuta ni llaman a OpenAI.
    settings = ServerSettings(_env_file=None, CORS_ORIGIN=ALLOWED_ORIGIN, LOG_LEVEL="INFO", FAKE_LLM=True)  # type: ignore[call-arg]
    return TestClient(create_app(settings))


@pytest.fixture()
def unconfigured_client() -> TestClient:
    """Servidor sin clave ni modelo falso: arranca, pero el agente no existe."""
    settings = ServerSettings(_env_file=None, CORS_ORIGIN=ALLOWED_ORIGIN, FAKE_LLM=False)  # type: ignore[call-arg]
    return TestClient(create_app(settings))
