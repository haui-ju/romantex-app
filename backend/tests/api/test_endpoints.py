import logging

import pytest

SECRET_TEXT = "texto-privado-del-cliente"


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"estado": "ok"}


def test_chat_returns_fixed_reply_and_logs_without_the_text(client, caplog):
    with caplog.at_level(logging.INFO, logger="app"):
        response = client.post("/chat", json={"mensaje": SECRET_TEXT})
    assert response.status_code == 200
    assert response.json()["respuesta"]
    assert any("mensaje recibido" in record.getMessage() for record in caplog.records)
    assert SECRET_TEXT not in caplog.text


@pytest.mark.parametrize("body", [{"mensaje": ""}, {"mensaje": "   "}, {}])
def test_chat_rejects_empty_or_missing_message(client, caplog, body):
    with caplog.at_level(logging.INFO, logger="app"):
        response = client.post("/chat", json=body)
    assert response.status_code == 422
    assert "mensaje recibido" not in caplog.text


def test_messages_of_the_single_conversation(client):
    response = client.get("/conversations/1/messages")
    assert response.status_code == 200
    assert response.json() == {"mensajes": []}


def test_other_conversation_is_not_found(client):
    assert client.get("/conversations/2/messages").status_code == 404


def test_each_request_is_logged_with_method_path_status_and_duration(client, caplog):
    with caplog.at_level(logging.INFO, logger="app"):
        client.get("/health")
    line = next(record.getMessage() for record in caplog.records if record.name == "app.access")
    assert line.startswith("GET /health 200 ")
    assert line.endswith(" ms")
