import logging
from collections.abc import Awaitable, Callable

from ..cache import TtlCache, normalize_key
from ..telemetry import current_recorder
from .models import FabricMatch, SearchFilters

logger = logging.getLogger("app.search")

DEFAULT_LIMIT = 5

Embed = Callable[[str], Awaitable[list[float]]]
Find = Callable[[list[float], str, SearchFilters, int], Awaitable[list[FabricMatch]]]


class SearchService:
    """De una necesidad escrita en lenguaje natural a las telas que mejor la responden."""

    def __init__(self, embed: Embed, find: Find, cache: TtlCache[list[FabricMatch]] | None = None) -> None:
        self._embed = embed
        self._find = find
        self._cache = cache

    async def search(
        self, query: str, filters: SearchFilters | None = None, limit: int = DEFAULT_LIMIT
    ) -> list[FabricMatch]:
        filters = filters or SearchFilters()
        # La clave incluye los filtros y el límite: la misma necesidad con «apto para mascotas» es otra búsqueda.
        key = f"{normalize_key(query)}|{filters.model_dump_json()}|{limit}"
        if self._cache is not None and (cached := self._cache.get(key)) is not None:
            if (recorder := current_recorder.get()) is not None:
                recorder.add_cache_hit()
            logger.info("búsqueda de fichas: salió de la caché")
            return cached
        if self._cache is not None:
            logger.info("búsqueda de fichas: no estaba en la caché")
        matches = await self._find(await self._embed(query), query, filters, limit)
        # Si la búsqueda falla lanza antes de llegar aquí y no se guarda nada; una lista vacía sí es un dato.
        if self._cache is not None:
            self._cache.put(key, matches)
        return matches
