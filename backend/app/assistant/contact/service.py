import logging
from typing import Protocol

from .link import build_whatsapp_url, clean_reason
from .models import ContactLink, ContactSummary

logger = logging.getLogger("app.contact")

FALLBACK_REASON = "Consulta de un cliente"


def fallback_link(number: str, button_label: str, message: str) -> ContactLink:
    """El botón con el texto del cliente tal cual, sin llamar a ningún modelo: él puede editarlo en WhatsApp."""
    return ContactLink(
        label=button_label,
        url=build_whatsapp_url(number, message),
        reason=FALLBACK_REASON,
    )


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
            # Un botón con el texto del cliente es mejor que ninguno.
            logger.exception("falló el resumen de la consulta; se usa el texto del cliente")
            return fallback_link(self._number, self._button_label, message)
        return ContactLink(
            label=self._button_label, url=build_whatsapp_url(self._number, text), reason=reason or FALLBACK_REASON
        )
