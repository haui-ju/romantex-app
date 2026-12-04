import pytest
from fastapi.testclient import TestClient

from app.core.settings import ServerSettings
from app.main import create_app

ALLOWED_ORIGIN = "http://localhost:3000"


@pytest.fixture()
def client() -> TestClient:
    """Servidor de prueba con configuración fija: no lee el .env ni necesita base ni OpenAI."""
    settings = ServerSettings(_env_file=None, CORS_ORIGIN=ALLOWED_ORIGIN, LOG_LEVEL="INFO")  # type: ignore[call-arg]
    return TestClient(create_app(settings))
