"""Lectura de variantes por sku en negocio.v_catalogo (db.md §4)."""

from typing import LiteralString

import psycopg

from .errors import ProductsUnavailable
from .models import ProductCard, Variant

CONNECT_TIMEOUT_SECONDS = 5
CURRENCY = "PEN"
# Qué es «a la venta»: lo usan las tarjetas del chat y el catálogo de la web.
ON_SALE: LiteralString = "activo"

# Solo variantes a la venta. Los valores viajan como parámetro: el SQL es fijo.
_SELECT = """
SELECT variante_id, sku, tela_id, tela, color, precio_metro, imagen_miniatura_url, imagen_url,
       ancho_cm, fibras, gramaje_gm2, martindale_ciclos,
       antimanchas, apto_mascotas, apto_exterior, repelente_agua
FROM negocio.v_catalogo
WHERE {on_sale} AND {condition}
ORDER BY tela, precio_metro, sku
"""
_BY_SKU = _SELECT.format(on_sale=ON_SALE, condition="sku = ANY(%(values)s)")
_BY_FABRIC = _SELECT.format(on_sale=ON_SALE, condition="tela_id = ANY(%(values)s)")
_FALLBACK = "—"


def _yes_no(value: bool | None) -> str:
    return _FALLBACK if value is None else ("Sí" if value else "No")


def _number(value: int | None, unit: str) -> str:
    return _FALLBACK if value is None else f"{value} {unit}"


def _variant(row: tuple) -> Variant:
    (
        variant_id, sku, fabric_id, fabric, color, price, thumbnail, image,
        width, fibers, weight, martindale, stain, pets, outdoor, water,
    ) = row  # fmt: skip
    return Variant(
        card=ProductCard(
            id=variant_id,
            sku=sku,
            name=fabric,
            color=color,
            price_per_meter=float(price),
            currency=CURRENCY,
            thumbnail_url=thumbnail,
            image_url=image,
        ),
        fabric_id=fabric_id,
        fabric=fabric,
        attributes={
            "Precio por metro": f"S/ {float(price):.2f}",
            "Ancho": _number(width, "cm"),
            "Composición": fibers or _FALLBACK,
            "Gramaje": _number(weight, "g/m²"),
            "Martindale": _number(martindale, "ciclos"),
            "Antimanchas": _yes_no(stain),
            "Apta para mascotas": _yes_no(pets),
            "Apta para exterior": _yes_no(outdoor),
            "Repelente al agua": _yes_no(water),
        },
    )


async def _fetch(database_url: str, statement: LiteralString, values: list) -> list[Variant]:
    try:
        async with await psycopg.AsyncConnection.connect(database_url, connect_timeout=CONNECT_TIMEOUT_SECONDS) as conn:
            rows = await (await conn.execute(statement, {"values": values})).fetchall()
    except psycopg.Error as error:
        # Sin el mensaje de la librería: puede traer el servidor y el usuario.
        raise ProductsUnavailable("No se pudo consultar las variantes.") from error
    return [_variant(row) for row in rows]


async def find_variants(database_url: str, skus: list[str]) -> dict[str, Variant]:
    """Las variantes a la venta con esos skus, indexadas por sku (las que no existen no aparecen)."""
    return {variant.card.sku: variant for variant in await _fetch(database_url, _BY_SKU, skus)}


async def find_fabric_variants(database_url: str, fabric_ids: list[int]) -> list[Variant]:
    """Las variantes a la venta de esas telas."""
    return await _fetch(database_url, _BY_FABRIC, fabric_ids)
