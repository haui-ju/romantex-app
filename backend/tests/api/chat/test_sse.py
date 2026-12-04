import json

from app.api.chat.sse import DONE, error_event, text_event


def test_text_event_is_a_data_line_with_json_and_keeps_accents():
    event = text_event("¿Qué telas?")
    assert event.startswith("data: ") and event.endswith("\n\n")
    assert json.loads(event.removeprefix("data: ")) == {"texto": "¿Qué telas?"}
    assert "¿Qué" in event  # sin escapar a ¿


def test_error_event_and_done():
    assert json.loads(error_event("Falló").removeprefix("data: ")) == {"error": "Falló"}
    assert DONE == "data: [DONE]\n\n"
