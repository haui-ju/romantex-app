import json

DONE = "data: [DONE]\n\n"


def _event(payload: dict[str, str]) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


def text_event(text: str) -> str:
    return _event({"texto": text})


def error_event(message: str) -> str:
    return _event({"error": message})
