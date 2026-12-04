from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .agent.graph import build_graph
from .agent.model import build_chat_model
from .chat.router import router as chat_router
from .conversations.router import router as conversations_router
from .core.logging import RequestLogMiddleware, configure_logging
from .core.settings import ServerSettings, load_settings
from .core.tracing import configure_tracing
from .docs import build_docs_router
from .health.router import router as health_router


def create_app(settings: ServerSettings | None = None) -> FastAPI:
    settings = settings or load_settings()
    configure_logging(settings.log_level)
    configure_tracing(settings)

    app = FastAPI(title="Asistente ROMANTEX", docs_url=None, redoc_url=None)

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
    app.state.agent = build_graph(model) if model else None

    app.include_router(health_router)
    app.include_router(chat_router)
    app.include_router(conversations_router)
    app.include_router(build_docs_router(app))
    return app


app = create_app()
