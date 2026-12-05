"""Búsqueda híbrida: filtros exactos, significado y palabras sobre las fichas."""

from .errors import SearchUnavailable
from .factory import build_search
from .models import FabricMatch, SearchFilters, Section
from .service import SearchService

__all__ = ["FabricMatch", "SearchFilters", "SearchService", "SearchUnavailable", "Section", "build_search"]
