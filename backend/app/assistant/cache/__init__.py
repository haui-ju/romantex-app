"""Caché en memoria con expiración para los resultados de las consultas. No depende de otras cajas."""

from .keys import normalize_key
from .ttl import TtlCache

__all__ = ["TtlCache", "normalize_key"]
