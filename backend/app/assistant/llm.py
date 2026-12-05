import logging
from collections.abc import Sequence
from typing import Any

from langchain_core.language_models import BaseChatModel
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from ..common.settings import ServerSettings

logger = logging.getLogger("app.agent")

FAKE_REPLY = "Hola, soy el asistente de ROMANTEX (respuesta de prueba, sin modelo real)."


class FakeAnswerModel(FakeListChatModel):
    """Texto fijo, sin red. Acepta tools como un modelo real, pero nunca pide ninguna."""

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any) -> Runnable:
        return self


def openai_options(settings: ServerSettings) -> dict[str, Any]:
    """Clave, reintentos y tiempo de espera, iguales para todos los clientes de OpenAI del asistente."""
    return {
        "api_key": settings.openai_api_key,
        "max_retries": settings.openai_max_retries,
        "timeout": settings.openai_timeout_seconds,
    }


def _build_openai_model(settings: ServerSettings, variable: str, model_name: str, **options: Any) -> ChatOpenAI | None:
    """ChatOpenAI con el modelo indicado, o None (avisando qué falta, sin exponer la clave)."""
    missing = [
        name
        for name, value in (("OPENAI_API_KEY", settings.openai_api_key.get_secret_value()), (variable, model_name))
        if not value
    ]
    if missing:
        logger.warning("El modelo no está configurado: falta %s", ", ".join(missing))
        return None
    return ChatOpenAI(model=model_name, **openai_options(settings), **options)


def build_chat_model(settings: ServerSettings) -> BaseChatModel | None:
    """Devuelve el modelo del agente, o None si falta configuración (el servidor arranca igual)."""
    if settings.fake_llm:
        # Sin red y sin costo: es para las pruebas automáticas, por eso se avisa fuerte si queda encendido.
        logger.warning("FAKE_LLM está encendido: sin llamar a OpenAI, todo es consulta y se responde un texto fijo")
        return FakeAnswerModel(responses=[FAKE_REPLY])
    return _build_openai_model(settings, "ANSWER_MODEL", settings.answer_model, streaming=True)


def build_router_model(settings: ServerSettings) -> BaseChatModel | None:
    """Modelo del clasificador de intención, o None si falta configuración o FAKE_LLM está encendido.

    El modelo falso no sabe producir salida estructurada, por eso con FAKE_LLM no hay clasificador.
    """
    if settings.fake_llm:
        logger.info("FAKE_LLM está encendido: no se construye el clasificador de intención")
        return None
    return _build_openai_model(settings, "ROUTER_MODEL", settings.router_model)


def build_embeddings(settings: ServerSettings) -> OpenAIEmbeddings:
    """El mismo modelo de embeddings con el que `reembed` vectorizó el diccionario y las fichas."""
    # Sin check_embedding_ctx_length la librería no descarga un tokenizador para textos que son cortos.
    return OpenAIEmbeddings(
        model=settings.embedding_model, **openai_options(settings), check_embedding_ctx_length=False
    )
