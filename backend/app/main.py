from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.chat.router import router as chat_router
from .api.conversations.router import router as conversations_router
from .api.health.router import router as health_router
from .assistant.agent.graph import build_graph
from .assistant.agent.model import build_chat_model
from .assistant.behavior.models import Behavior
from .assistant.behavior.prompt import build_system_prompt
from .assistant.behavior.reader import load_behavior
from .common.docs import build_docs_router
from .common.logging import RequestLogMiddleware, configure_logging
from .common.settings import ServerSettings, load_settings
from .common.tracing import configure_tracing


def create_app(settings: ServerSettings | None = None, behavior: Behavior | None = None) -> FastAPI:
    settings = settings or load_settings()
    # Se valida siempre al arrancar: un archivo roto de behavior-agent/ impide arrancar (InvalidBehavior).
    behavior = behavior or load_behavior()
    configure_logging(settings.log_level)
    configure_tracing(settings)

    app = FastAPI(title="Asistente ROMANTEX", docs_url=None, redoc_url=None)
    app.state.behavior = behavior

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
    model = build_chat_model(settings)
    app.state.agent = build_graph(model, build_system_prompt(behavior), behavior.policy.version) if model else None

    app.include_router(health_router)
    app.include_router(chat_router)
    app.include_router(conversations_router)
    app.include_router(build_docs_router(app))
    return app


app = create_app()
