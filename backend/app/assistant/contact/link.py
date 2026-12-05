import re
from urllib.parse import quote

from .models import MAX_MESSAGE_CHARS, MAX_REASON_CHARS

_CONTROL = re.compile(r"[\x00-\x1f\x7f]+")


def clean(text: str, limit: int) -> str:
    """Una sola línea, sin caracteres de control y recortada: lo que sale del modelo no se confía tal cual."""
    return _CONTROL.sub(" ", text).strip()[:limit].strip()


def build_whatsapp_url(number: str, message: str) -> str:
    """El enlace de wa.me con el mensaje ya escrito y codificado."""
    return f"https://wa.me/{number}?text={quote(clean(message, MAX_MESSAGE_CHARS), safe='')}"


def clean_reason(reason: str) -> str:
    return clean(reason, MAX_REASON_CHARS)
