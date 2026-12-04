import json

from app.api.contract.events import (
    DONE,
    STREAM_HEADER,
    ErrorEvent,
    FinishEvent,
    FinishStepEvent,
    StartEvent,
    StartStepEvent,
    TextDeltaEvent,
    TextEndEvent,
    TextStartEvent,
    to_sse,
)
from app.api.contract.parts import ActionsData, ActionsPart, Button, StatusData, StatusPart


def _payload(event: str) -> dict:
    assert event.startswith("data: ") and event.endswith("\n\n")
    return json.loads(event.removeprefix("data: "))


def test_text_delta_is_a_data_line_and_keeps_accents():
    event = to_sse(TextDeltaEvent(id="t1", delta="¿Qué telas?"))
    assert _payload(event) == {"type": "text-delta", "id": "t1", "delta": "¿Qué telas?"}
    assert "¿Qué" in event  # sin escapar a ¿


def test_events_use_the_protocol_names():
    assert _payload(to_sse(StartEvent(message_id="m1"))) == {"type": "start", "messageId": "m1"}
    assert _payload(to_sse(StartStepEvent())) == {"type": "start-step"}
    assert _payload(to_sse(TextStartEvent(id="t1"))) == {"type": "text-start", "id": "t1"}
    assert _payload(to_sse(TextEndEvent(id="t1"))) == {"type": "text-end", "id": "t1"}
    assert _payload(to_sse(ErrorEvent(error_text="Falló"))) == {"type": "error", "errorText": "Falló"}
    assert _payload(to_sse(FinishStepEvent())) == {"type": "finish-step"}
    assert _payload(to_sse(FinishEvent(finish_reason="stop"))) == {"type": "finish", "finishReason": "stop"}


def test_finish_without_reason_omits_it():
    assert _payload(to_sse(FinishEvent())) == {"type": "finish"}


def test_a_data_part_is_emitted_as_type_id_and_data():
    part = ActionsPart(id="a1", data=ActionsData(botones=[Button(etiqueta="Comparar", prompt="Compara las 3 telas")]))
    assert _payload(to_sse(part)) == {
        "type": "data-actions",
        "id": "a1",
        "data": {"botones": [{"etiqueta": "Comparar", "prompt": "Compara las 3 telas"}]},
    }


def test_status_is_emitted_as_transient():
    payload = _payload(to_sse(StatusPart(data=StatusData(etiqueta="Consultando el catálogo…"))))
    assert payload == {"type": "data-status", "data": {"etiqueta": "Consultando el catálogo…"}, "transient": True}


def test_done_and_header():
    assert DONE == "data: [DONE]\n\n"
    assert STREAM_HEADER == {"x-vercel-ai-ui-message-stream": "v1"}
