import logging
from functools import partial

from ...common.settings import ServerSettings
from .repository import insert_message, latest_messages
from .service import ConversationService

logger = logging.getLogger("app.conversations")

# Un único historial por ahora, la conversación 1 (solucion.md §7).
SINGLE_CONVERSATION_ID = 1


def build_conversations(settings: ServerSettings) -> ConversationService | None:
    """El historial de mensajes, o None si falta la base o FAKE_LLM está encendido: nada se guarda."""
    if settings.fake_llm:
        return None
    database_url = settings.app_database_url.get_secret_value()
    if not database_url:
        logger.warning("Sin historial de mensajes: falta DATABASE_URL_APP")
        return None
    return ConversationService(
        SINGLE_CONVERSATION_ID, partial(insert_message, database_url), partial(latest_messages, database_url)
    )
