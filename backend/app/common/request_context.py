from contextvars import ContextVar
from uuid import uuid4

# Identificador de la petición en curso. Un ContextVar sobrevive a los `await` y a las tareas que
# crea LangGraph (copian el contexto), así cada línea de log lo lleva sin pasarlo por cada función.
request_id: ContextVar[str | None] = ContextVar("request_id", default=None)


def new_request_id() -> str:
    """Un identificador corto y único: alcanza para seguir una petición en los logs."""
    return uuid4().hex[:12]
