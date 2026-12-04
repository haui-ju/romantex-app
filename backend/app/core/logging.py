import logging
import time

from starlette.types import ASGIApp, Message, Receive, Scope, Send

access_logger = logging.getLogger("app.access")


def configure_logging(level: str) -> None:
    """Deja el log de la aplicación en la terminal, con hora y nivel, al nivel pedido."""
    logger = logging.getLogger("app")
    logger.setLevel(level)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        logger.addHandler(handler)


class RequestLogMiddleware:
    """Escribe una línea por petición: método, ruta, estado y duración.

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

        async def send_and_capture_status(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, send_and_capture_status)
        finally:
            elapsed_ms = (time.perf_counter() - started) * 1000
            access_logger.info("%s %s %s %.1f ms", scope["method"], scope["path"], status, elapsed_ms)
