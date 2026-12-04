import logging

from langchain_core.language_models import BaseChatModel
from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_openai import ChatOpenAI

from ...common.settings import ServerSettings

logger = logging.getLogger("app.agent")

FAKE_REPLY = "Hola, soy el asistente de ROMANTEX (respuesta de prueba, sin modelo real)."


def build_chat_model(settings: ServerSettings) -> BaseChatModel | None:
    """Devuelve el modelo del agente, o None si falta configuración (el servidor arranca igual)."""
    if settings.fake_llm:
        # Sin red y sin costo: es para las pruebas automáticas, por eso se avisa fuerte si queda encendido.
        logger.warning("FAKE_LLM está encendido: el agente responde con un texto fijo, sin llamar a OpenAI")
        return FakeListChatModel(responses=[FAKE_REPLY])

    missing = [
        name
        for name, value in (
            ("OPENAI_API_KEY", settings.openai_api_key.get_secret_value()),
            ("ANSWER_MODEL", settings.answer_model),
        )
        if not value
    ]
    if missing:
        logger.warning("El agente no está configurado: falta %s", ", ".join(missing))
        return None
    return ChatOpenAI(model=settings.answer_model, api_key=settings.openai_api_key, streaming=True)
