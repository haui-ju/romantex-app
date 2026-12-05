"""Consulta del catálogo: de una pregunta a filas reales (texto a SQL)."""

from .factory import build_catalog
from .service import CatalogService
from .tool import build_query_catalog

__all__ = ["CatalogService", "build_catalog", "build_query_catalog"]
