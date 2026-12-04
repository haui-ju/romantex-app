import json

DONE = "data: [DONE]\n\n"

# Mensaje genérico: el detalle del proveedor va al log, no al cliente.
MODEL_ERROR_MESSAGE = "No pude generar la respuesta. Inténtalo de nuevo en unos segundos."


def _event(payload: dict[str, str]) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


def text_event(text: str) -> str:
    return _event({"texto": text})


def error_event(message: str = MODEL_ERROR_MESSAGE) -> str:
    return _event({"error": message})
