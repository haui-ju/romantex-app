import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from .api.chat.router import router as chat_router
from .api.conversations.factory import build_conversations
from .api.conversations.router import router as conversations_router
from .api.docs.router import router as docs_router
from .api.executions import build_executions
from .api.health.router import router as health_router
from .api.products.factory import build_catalog_reader
from .api.products.router import router as products_router
from .assistant.agent import build_agent
from .assistant.behavior import Behavior, load_behavior
from .assistant.contact import build_contact_fallback
from .assistant.memory import build_memory
from .common.logging import RequestLogMiddleware, configure_logging
from .common.settings import ServerSettings, load_settings
from .common.tracing import configure_tracing
from .common.validation import spanish_validation_error

logger = logging.getLogger("app")


def create_app(settings: ServerSettings | None = None, behavior: Behavior | None = None) -> FastAPI:
    settings = settings or load_settings()
    # Se valida siempre al arrancar: un archivo roto de behavior-agent/ impide arrancar (InvalidBehavior).
    behavior = behavior or load_behavior()
    configure_logging(settings.log_level, settings.log_format)
    configure_tracing(settings)

    # None sin base o con FAKE_LLM: el agente no recuerda entre mensajes.
    memory = build_memory(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if memory is None:
            yield
            return
        try:
            opened = await memory.open()
        except Exception:
            # Sin base el servidor sigue respondiendo con el agente sin memoria (el log no lleva la contraseña).
            logger.warning("Sin memoria de la conversación: la base no respondió")
            yield
            return
        # El pool necesita el lazo de eventos del servidor: el agente con memoria se arma recién ahora.
        app.state.agent = build_agent(settings, behavior, opened.checkpointer, opened.preferences)
        try:
            yield
        finally:
            await memory.close()

    app = FastAPI(title="Asistente ROMANTEX", docs_url=None, redoc_url=None, lifespan=lifespan)
    app.state.behavior = behavior
    app.state.chat_turn = asyncio.Lock()
    app.add_exception_handler(RequestValidationError, spanish_validation_error)  # type: ignore[arg-type]

    # El orden importa: el middleware agregado al último es el más externo. CORS va por dentro del registro de
    # peticiones para que las respuestas a OPTIONS (preflight) también queden en el log.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.cors_origin],
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "Accept"],
    )
    app.add_middleware(RequestLogMiddleware)

    # None si falta la clave o el modelo: el servidor arranca igual y POST /chat responde 503.
    app.state.agent = build_agent(settings, behavior)

    # None sin base o con FAKE_LLM: nada se guarda y el historial responde vacío.
    app.state.conversations = build_conversations(settings)

    # None sin base o con FAKE_LLM: no se guarda la fila de ejecución (las métricas en el log salen igual).
    app.state.executions = build_executions(settings)

    # None sin número de WhatsApp: si la respuesta falla, el cliente solo recibe el error.
    app.state.contact_fallback = build_contact_fallback(settings, behavior.policy.messages.contact_button)

    # None sin base: el catálogo responde 503.
    app.state.catalog = build_catalog_reader(settings)

    app.include_router(health_router)
    app.include_router(products_router)
    app.include_router(chat_router)
    app.include_router(conversations_router)
    app.include_router(docs_router)
    return app


app = create_app()
