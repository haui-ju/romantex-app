"""Consulta del catálogo: de una pregunta a filas reales (texto a SQL)."""

from .errors import CatalogUnavailable
from .factory import build_catalog
from .service import CatalogService

__all__ = ["CatalogService", "CatalogUnavailable", "build_catalog"]
