import json
import logging
import time
from datetime import UTC, datetime
from typing import Literal

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .request_context import new_request_id, request_id

access_logger = logging.getLogger("app.access")

REQUEST_ID_HEADER = "X-Request-Id"


class RequestIdFilter(logging.Filter):
    """Copia el identificador de la petición en curso a cada registro."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id.get()
        return True


class JsonFormatter(logging.Formatter):
    """Una línea JSON por registro, lista para CloudWatch Logs.

    Un registro con `emf` (las métricas de una respuesta) se escribe como su propio objeto: CloudWatch reconoce
    su bloque `_aws` y crea las métricas; mezclarlo con los campos normales rompería ese reconocimiento. Solo se
    le agrega `request_id`: un campo que no es métrica ni dimensión, para enlazarlo con las líneas de log.
    """

    def format(self, record: logging.LogRecord) -> str:
        emf = getattr(record, "emf", None)
        if emf is not None:
            current = getattr(record, "request_id", None)
            return json.dumps({**emf, **({"request_id": current} if current else {})}, ensure_ascii=False)
        line: dict[str, object] = {
            "time": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if (current := getattr(record, "request_id", None)) is not None:
            line["request_id"] = current
        if record.exc_info:
            line["exc"] = self.formatException(record.exc_info)
        return json.dumps(line, ensure_ascii=False)


class TextFormatter(logging.Formatter):
    """El formato legible para trabajar en la terminal; agrega el identificador si existe."""

    def __init__(self) -> None:
        super().__init__("%(asctime)s %(levelname)s %(name)s: %(message)s")

    def format(self, record: logging.LogRecord) -> str:
        text = super().format(record)
        current = getattr(record, "request_id", None)
        return f"{text} [{current}]" if current else text


def log_sdk_retries(handler: logging.Handler) -> None:
    """Muestra los reintentos del cliente de OpenAI con el mismo formato que el resto del log.

    El SDK reintenta por debajo de LangChain y solo lo avisa en este logger («Retrying request in 0.4 seconds
    (retry 1 of 2)»): el aviso trae la espera y el intento, nunca el texto del cliente. En INFO no escribe más.
    """
    sdk = logging.getLogger("openai._base_client")
    sdk.setLevel(logging.INFO)
    sdk.addHandler(handler)
    sdk.propagate = False  # sin esto saldría dos veces si el servidor configura el logger raíz


def configure_logging(level: str, log_format: Literal["json", "text"] = "json") -> None:
    """Deja el log de la aplicación en la terminal, al nivel pedido y en el formato pedido."""
    logger = logging.getLogger("app")
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.addFilter(RequestIdFilter())
        handler.setFormatter(JsonFormatter() if log_format == "json" else TextFormatter())
        logger.addHandler(handler)
        log_sdk_retries(handler)


class RequestLogMiddleware:
    """Fija el identificador de la petición y escribe una línea: método, ruta, estado y duración.

    Es ASGI puro (no BaseHTTPMiddleware) para no interferir con las respuestas en streaming que llegan en B8.
    No registra el cuerpo: el texto del usuario no debe quedar en los logs.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        started = time.perf_counter()
        status = 500  # si la aplicación falla antes de responder, queda registrado como error
        current = new_request_id()
        token = request_id.set(current)

        async def send_and_capture_status(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                MutableHeaders(scope=message)[REQUEST_ID_HEADER] = current
            await send(message)

        try:
            await self.app(scope, receive, send_and_capture_status)
        finally:
            elapsed_ms = (time.perf_counter() - started) * 1000
            access_logger.info("%s %s %s %.1f ms", scope["method"], scope["path"], status, elapsed_ms)
            request_id.reset(token)
