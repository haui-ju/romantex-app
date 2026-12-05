"""Variantes y servicio de productos falsos, para las pruebas de las tools y del flujo."""

from app.assistant.products import ProductService, Variant
from app.assistant.products.models import ProductCard


def variant(sku: str, fabric: str = "Lino", color: str = "Rojo", fabric_id: int = 1, price: float = 10.0) -> Variant:
    return Variant(
        card=ProductCard(
            id=1, sku=sku, name=fabric, color=color, price_per_meter=price, currency="PEN",
            thumbnail_url="t", image_url="i",
        ),
        fabric_id=fabric_id,
        fabric=fabric,
        attributes={"Precio por metro": f"S/ {price:.2f}", "Ancho": "140 cm"},
    )  # fmt: skip


def service(*variants: Variant) -> ProductService:
    async def find(skus: list[str]) -> dict[str, Variant]:
        return {v.card.sku: v for v in variants if v.card.sku in skus}

    async def find_of_fabrics(fabric_ids: list[int]) -> list[Variant]:
        return [v for v in variants if v.fabric_id in fabric_ids]

    return ProductService(find, find_of_fabrics)
