from collections.abc import Awaitable, Callable

from .models import FabricMatch, SearchFilters

DEFAULT_LIMIT = 5

Embed = Callable[[str], Awaitable[list[float]]]
Find = Callable[[list[float], str, SearchFilters, int], Awaitable[list[FabricMatch]]]


class SearchService:
    """De una necesidad escrita en lenguaje natural a las telas que mejor la responden."""

    def __init__(self, embed: Embed, find: Find) -> None:
        self._embed = embed
        self._find = find

    async def search(
        self, query: str, filters: SearchFilters | None = None, limit: int = DEFAULT_LIMIT
    ) -> list[FabricMatch]:
        return await self._find(await self._embed(query), query, filters or SearchFilters(), limit)
