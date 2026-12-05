"""Moderación de la entrada: ¿el mensaje del cliente es ofensivo o dañino?"""

from .errors import ModerationUnavailable
from .factory import build_moderation
from .service import ModerationService

__all__ = ["ModerationService", "ModerationUnavailable", "build_moderation"]
