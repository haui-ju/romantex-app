"""Derivar a una persona: resumen de la consulta y enlace de WhatsApp con el mensaje escrito."""

from .factory import build_contact, build_contact_fallback
from .models import ContactLink, ContactSummary
from .service import ContactService

__all__ = ["ContactLink", "ContactService", "ContactSummary", "build_contact", "build_contact_fallback"]
