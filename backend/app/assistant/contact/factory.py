import logging

from langchain_core.language_models import BaseChatModel

from ...common.settings import ServerSettings
from .service import ContactService
from .summarizer import ContactSummarizer

logger = logging.getLogger("app.contact")


def build_contact(
    settings: ServerSettings, model: BaseChatModel, summary_prompt: str, button_label: str
) -> ContactService | None:
    """La derivación a un asesor, o None si no hay número: el agente responde que no puede derivar."""
    if not settings.whatsapp_number:
        logger.warning("Sin derivación a un asesor: falta WHATSAPP_NUMBER")
        return None
    return ContactService(settings.whatsapp_number, ContactSummarizer(model, summary_prompt), button_label)
