import json
import logging

import pytest

from app.assistant.llm import FAKE_REPLY

SECRET_TEXT = "texto-privado-del-cliente"


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"estado": "ok"}


def _events(response) -> list[str]:
    return [line.removeprefix("data: ") for line in response.text.split("\n\n") if line]


def test_chat_streams_the_answer_and_logs_without_the_text(client, caplog):
    with caplog.at_level(logging.INFO, logger="app"):
        response = client.post("/chat", json={"mensaje": SECRET_TEXT})
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.headers["x-vercel-ai-ui-message-stream"] == "v1"
    events = _events(response)
    assert events[-1] == "[DONE]"
    decoded = [json.loads(event) for event in events[:-1]]
    assert decoded[0]["type"] == "start" and decoded[-1]["type"] == "finish"
    behavior = client.app.state.behavior
    assert [event["data"]["etiqueta"] for event in decoded if event["type"] == "data-status"] == [
        behavior.policy.messages.understanding_status
    ]
    text = "".join(event["delta"] for event in decoded if event["type"] == "text-delta")
    assert text == FAKE_REPLY  # con FAKE_LLM todo es consulta y redacta el modelo falso
    assert "data-actions" not in [event["type"] for event in decoded]
    assert any("mensaje recibido" in record.getMessage() for record in caplog.records)
    assert SECRET_TEXT not in caplog.text


@pytest.mark.parametrize("body", [{"mensaje": ""}, {"mensaje": "   "}, {}])
def test_chat_rejects_empty_or_missing_message(client, caplog, body):
    with caplog.at_level(logging.INFO, logger="app"):
        response = client.post("/chat", json=body)
    assert response.status_code == 422
    assert "mensaje recibido" not in caplog.text


def test_chat_without_agent_is_503_in_spanish(unconfigured_client):
    response = unconfigured_client.post("/chat", json={"mensaje": "hola"})
    assert response.status_code == 503
    assert "no está configurado" in response.json()["detail"]


def test_server_without_agent_still_starts(unconfigured_client):
    assert unconfigured_client.get("/health").status_code == 200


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


def test_the_response_and_the_log_line_share_the_request_id(client, caplog):
    with caplog.at_level(logging.INFO, logger="app"):
        response = client.get("/health")
    record = next(record for record in caplog.records if record.name == "app.access")
    assert response.headers["X-Request-Id"] == record.request_id  # type: ignore[attr-defined]


def _max_chars(client) -> int:
    return client.app.state.behavior.policy.limits.max_message_chars


def test_message_over_the_limit_is_422_in_spanish_and_never_reaches_the_model(client, caplog):
    limit = _max_chars(client)
    with caplog.at_level(logging.INFO, logger="app"):
        response = client.post("/chat", json={"mensaje": "a" * (limit + 1)})
    assert response.status_code == 422
    assert f"máximo {limit} caracteres" in response.json()["detail"]
    assert "mensaje recibido" not in caplog.text  # no llegó a procesarse


def test_message_exactly_at_the_limit_is_accepted(client):
    response = client.post("/chat", json={"mensaje": "a" * _max_chars(client)})
    assert response.status_code == 200
    assert response.text.rstrip().endswith("[DONE]")


ACTIONS = {"botones": [{"etiqueta": "Ok", "prompt": "ok"}]}


def test_the_messages_come_from_the_service_in_the_use_chat_format(client):
    from app.api.conversations.service import ConversationService

    stored = [
        (1, "usuario", [{"type": "text", "text": "Hola"}]),
        (
            2,
            "asistente",
            [
                {"type": "text", "text": "Buenas"},
                {"type": "data-actions", "data": {"botones": [{"etiqueta": "Ok", "prompt": "ok"}]}},
            ],
        ),
    ]

    async def insert(conversation_id, role, parts):
        return None

    async def latest(conversation_id):
        return stored

    client.app.state.conversations = ConversationService(1, insert, latest)
    body = client.get("/conversations/1/messages").json()
    assert [(m["id"], m["role"]) for m in body["mensajes"]] == [("1", "user"), ("2", "assistant")]
    assert [part["type"] for part in body["mensajes"][1]["parts"]] == ["text", "data-actions"]
    assert "id" not in body["mensajes"][1]["parts"][1]  # sin nulos, como en el flujo SSE
    assert client.get("/conversations/2/messages").status_code == 404


def test_a_failing_history_answers_503_without_details(client):
    from app.api.conversations.errors import HistoryUnavailable
    from app.api.conversations.service import ConversationService

    async def broken(*args):
        raise HistoryUnavailable("No se pudo leer el historial.")

    client.app.state.conversations = ConversationService(1, broken, broken)
    response = client.get("/conversations/1/messages")
    assert response.status_code == 503 and "No se pudo" not in response.text
