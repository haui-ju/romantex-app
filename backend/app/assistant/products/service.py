from collections.abc import Awaitable, Callable

from .models import Comparison, ComparisonRow, ProductCard, Variant

FindVariants = Callable[[list[str]], Awaitable[dict[str, Variant]]]
FindFabricVariants = Callable[[list[int]], Awaitable[list[Variant]]]


class ProductService:
    """De una lista de skus a tarjetas y tabla comparativa, siempre con datos de la base."""

    def __init__(self, find: FindVariants, find_of_fabrics: FindFabricVariants) -> None:
        self._find = find
        self._find_of_fabrics = find_of_fabrics

    async def _ordered(self, skus: list[str]) -> list[Variant]:
        # Sin repetidos y en el orden pedido; los skus que la base no conoce simplemente no salen.
        unique = list(dict.fromkeys(skus))
        found = await self._find(unique)
        return [found[sku] for sku in unique if sku in found]

    async def cards(self, skus: list[str]) -> list[ProductCard]:
        return [variant.card for variant in await self._ordered(skus)]

    async def of_fabrics(self, fabric_ids: list[int]) -> dict[int, list[ProductCard]]:
        """Las variantes a la venta de cada tela, para que el modelo conozca sus skus."""
        grouped: dict[int, list[ProductCard]] = {fabric_id: [] for fabric_id in fabric_ids}
        for variant in await self._find_of_fabrics(fabric_ids):
            grouped[variant.fabric_id].append(variant.card)
        return grouped

    async def comparison(self, skus: list[str]) -> Comparison | None:
        """La tabla de esas variantes, o None si quedan menos de 2 para comparar."""
        variants = await self._ordered(skus)
        if len(variants) < 2:
            return None
        rows = [
            ComparisonRow(attribute=attribute, values=[variant.attributes[attribute] for variant in variants])
            for attribute in variants[0].attributes
        ]
        return Comparison(columns=[f"{v.fabric} · {v.card.color}" for v in variants], rows=rows)
