"""Lectura del catálogo en negocio y rag (db.md §4). El SQL es fijo: los valores viajan como parámetros."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any, LiteralString

import psycopg
from psycopg.rows import dict_row

from ...assistant.products import ON_SALE
from .errors import CatalogReadFailed

CONNECT_TIMEOUT_SECONDS = 5

Row = dict[str, Any]

_SELECT = """
SELECT variante_id, tela_id, codigo_tela, tela, tipo_tejido, descripcion_corta, usos, repelente_agua, antimanchas,
       apto_mascotas, apto_exterior, fibras, gramaje_gm2, ancho_cm, martindale_ciclos, solidez_luz, lavado,
       sku, color, familia, hex, tono, precio_metro, stock_metros, imagen_miniatura_url, imagen_url
FROM negocio.v_catalogo
WHERE {on_sale} AND {condition}
ORDER BY tela, precio_metro, sku
"""
_ALL = _SELECT.format(on_sale=ON_SALE, condition="true")
# Todas las variantes a la venta de la tela del sku, solo si ese sku también lo está.
_FABRIC_OF = _SELECT.format(
    on_sale=ON_SALE,
    condition=f"tela_id = (SELECT tela_id FROM negocio.v_catalogo WHERE {ON_SALE} AND sku = %(sku)s)",
)
_CREDIT = """
SELECT imagen_autor AS autor, imagen_fuente_url AS fuente_url, imagen_licencia AS licencia
FROM negocio.variantes WHERE sku = %(sku)s
"""
_SHEET = """
SELECT seccion, contenido AS texto FROM rag.fragmentos WHERE tela_id = %(fabric_id)s
ORDER BY array_position(ARRAY['descripcion', 'usos', 'especificaciones', 'cuidado'], seccion)
"""


@asynccontextmanager
async def _connection(database_url: str) -> AsyncIterator[psycopg.AsyncConnection]:
    try:
        async with await psycopg.AsyncConnection.connect(database_url, connect_timeout=CONNECT_TIMEOUT_SECONDS) as conn:
            yield conn
    except psycopg.Error as error:
        # Sin el mensaje de la librería: puede traer el servidor y el usuario.
        raise CatalogReadFailed("No se pudo leer el catálogo.") from error


async def _rows(conn: psycopg.AsyncConnection, statement: LiteralString, values: Row | None = None) -> list[Row]:
    async with conn.cursor(row_factory=dict_row) as cursor:
        await cursor.execute(statement, values)
        return await cursor.fetchall()


async def variants_on_sale(database_url: str) -> list[Row]:
    async with _connection(database_url) as conn:
        return await _rows(conn, _ALL)


async def fabric_of(database_url: str, sku: str) -> tuple[list[Row], Row, list[Row]] | None:
    """Las variantes a la venta de la tela de `sku`, el crédito de su foto y su ficha; None si no está a la venta."""
    async with _connection(database_url) as conn:
        variants = await _rows(conn, _FABRIC_OF, {"sku": sku})
        if not variants:
            return None
        (credit,) = await _rows(conn, _CREDIT, {"sku": sku})
        sheet = await _rows(conn, _SHEET, {"fabric_id": variants[0]["tela_id"]})
    return variants, credit, sheet
