import logging
from typing import Protocol

from .link import build_whatsapp_url, clean, clean_reason
from .models import MAX_MESSAGE_CHARS, ContactLink, ContactSummary

logger = logging.getLogger("app.contact")

FALLBACK_REASON = "Consulta de un cliente"


class Summarize(Protocol):
    async def summarize(self, message: str) -> ContactSummary: ...


class ContactService:
    """Del mensaje del cliente al botón de WhatsApp con la consulta resumida."""

    def __init__(self, number: str, summarizer: Summarize, button_label: str) -> None:
        self._number = number
        self._summarizer = summarizer
        self._button_label = button_label

    async def link_for(self, message: str) -> ContactLink:
        try:
            summary = await self._summarizer.summarize(message)
            text, reason = summary.message, clean_reason(summary.reason)
        except Exception:
            # Un botón con el texto del cliente es mejor que ninguno: él puede editarlo en WhatsApp.
            logger.exception("falló el resumen de la consulta; se usa el texto del cliente")
            text, reason = clean(message, MAX_MESSAGE_CHARS), FALLBACK_REASON
        return ContactLink(
            label=self._button_label, url=build_whatsapp_url(self._number, text), reason=reason or FALLBACK_REASON
        )
