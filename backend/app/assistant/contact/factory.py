import logging
from collections.abc import Callable
from functools import partial

from langchain_core.language_models import BaseChatModel

from ...common.settings import ServerSettings
from .models import ContactLink
from .service import ContactService, fallback_link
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


def build_contact_fallback(settings: ServerSettings, button_label: str) -> Callable[[str], ContactLink] | None:
    """El botón de WhatsApp sin modelo, para cuando la respuesta falla; None si no hay número."""
    if not settings.whatsapp_number:
        return None
    return partial(fallback_link, settings.whatsapp_number, button_label)
