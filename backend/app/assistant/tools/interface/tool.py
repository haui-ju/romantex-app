import logging

from langchain_core.tools import BaseTool, StructuredTool
from pydantic import BaseModel, Field

from ...products import Comparison, ProductCard, ProductService, ProductsUnavailable

logger = logging.getLogger("app.tools")

SHOW_PRODUCT_CARDS = "show_product_cards"
SHOW_COMPARISON_TABLE = "show_comparison_table"
MAX_CARDS = 6
MIN_COMPARED, MAX_COMPARED = 2, 4
# Textos para el modelo, no para el cliente.
UNAVAILABLE = "No se pudo mostrar ahora. Responde solo con texto y no inventes datos."


class ShowProductCardsInput(BaseModel):
    skus: list[str] = Field(
        min_length=1, max_length=MAX_CARDS, description="Skus de las telas a mostrar, tal como los devolvió la consulta"
    )


class ShowComparisonTableInput(BaseModel):
    skus: list[str] = Field(
        min_length=MIN_COMPARED,
        max_length=MAX_COMPARED,
        description="Skus de las telas a comparar, tal como los devolvió la consulta",
    )


def _unknown(requested: list[str], shown: list[str]) -> str:
    missing = [sku for sku in dict.fromkeys(requested) if sku not in shown]
    return f" Descartados por no existir o no estar a la venta: {', '.join(missing)}." if missing else ""


def build_show_product_cards(products: ProductService) -> BaseTool:
    """Tarjetas con datos de la base: el modelo solo elige cuáles."""

    async def show_product_cards(skus: list[str]) -> tuple[str, list[ProductCard]]:
        try:
            cards = await products.cards(skus)
        except ProductsUnavailable as error:
            logger.warning("tarjetas no disponibles: %s", error)
            return UNAVAILABLE, []
        shown = [card.sku for card in cards]
        return f"Tarjetas mostradas: {', '.join(shown) or 'ninguna'}.{_unknown(skus, shown)}", cards

    return StructuredTool.from_function(
        coroutine=show_product_cards,
        name=SHOW_PRODUCT_CARDS,
        description=(
            f"Muestra debajo de tu respuesta una tarjeta (foto, color y precio) por cada tela, hasta {MAX_CARDS}. "
            "Úsala cuando hables de telas concretas. Los datos los pone el sistema; tú solo das los skus."
        ),
        args_schema=ShowProductCardsInput,
        response_format="content_and_artifact",
    )


def build_show_comparison_table(products: ProductService) -> BaseTool:
    """Tabla comparativa con filas fijas y datos de la base."""

    async def show_comparison_table(skus: list[str]) -> tuple[str, Comparison | None]:
        try:
            table = await products.comparison(skus)
        except ProductsUnavailable as error:
            logger.warning("tabla no disponible: %s", error)
            return UNAVAILABLE, None
        if table is None:
            return f"No se pudo comparar: hacen falta al menos {MIN_COMPARED} telas que existan.", None
        return f"Tabla mostrada con: {', '.join(table.columns)}.", table

    return StructuredTool.from_function(
        coroutine=show_comparison_table,
        name=SHOW_COMPARISON_TABLE,
        description=(
            f"Muestra una tabla que compara de {MIN_COMPARED} a {MAX_COMPARED} telas (precio, ancho, composición, "
            "gramaje, resistencia y cuidados). Úsala cuando el cliente pida comparar."
        ),
        args_schema=ShowComparisonTableInput,
        response_format="content_and_artifact",
    )
