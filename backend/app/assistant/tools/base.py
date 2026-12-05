"""Lo que comparten todas las tools: el aviso de avance y la protección contra el fallo de un servicio."""

import logging
from collections.abc import Awaitable, Callable
from functools import wraps

from langgraph.config import get_stream_writer

from ..progress import Progress


def announce(label: str) -> None:
    """Avisa al cliente, en el flujo, qué está haciendo la tool."""
    get_stream_writer()(Progress(label=label))


def guarded[**Params, Result](
    errors: type[Exception] | tuple[type[Exception], ...], fallback: Result, logger: logging.Logger, what: str
) -> Callable[[Callable[Params, Awaitable[Result]]], Callable[Params, Awaitable[Result]]]:
    """Si el servicio de la tool falla con uno de `errors`, lo registra y devuelve `fallback` en vez de propagarlo.

    El modelo recibe el texto de `fallback` (no la excepción) y lo explica con sus palabras.
    """

    def decorator(run: Callable[Params, Awaitable[Result]]) -> Callable[Params, Awaitable[Result]]:
        @wraps(run)
        async def wrapper(*args: Params.args, **kwargs: Params.kwargs) -> Result:
            try:
                return await run(*args, **kwargs)
            except errors as error:
                logger.warning("%s no disponible: %s", what, error)
                return fallback

        return wrapper

    return decorator
