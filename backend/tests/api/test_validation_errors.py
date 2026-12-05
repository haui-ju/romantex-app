"""El 422 de la API habla español y conserva la forma de FastAPI."""

import pytest
from fastapi.testclient import TestClient

from app.common.settings import ServerSettings
from app.main import create_app


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ('{"mensaje": ""}', "no puede estar vacío"),
        ('{"mensaje": "   "}', "no puede estar vacío"),
        ("{}", "falta este campo"),
        ('{"mensaje": 3}', "debe ser texto"),
        ("[1]", "debe ser un objeto JSON"),
        ("{roto", "el cuerpo no es un JSON válido"),
    ],
)
def test_a_rejected_body_is_explained_in_spanish(body, expected):
    client = TestClient(create_app(ServerSettings(_env_file=None, FAKE_LLM=True)))  # type: ignore[call-arg]
    response = client.post("/chat", content=body, headers={"content-type": "application/json"})
    assert response.status_code == 422
    (item,) = response.json()["detail"]
    assert item["msg"] == expected and item["type"] and item["loc"][0] == "body"
