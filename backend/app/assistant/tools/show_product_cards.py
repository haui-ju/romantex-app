import logging

from langchain_core.tools import BaseTool, StructuredTool
from pydantic import BaseModel, Field

from ..products import ProductCard, ProductService, ProductsUnavailable
from .base import guarded

logger = logging.getLogger("app.tools")

SHOW_PRODUCT_CARDS = "show_product_cards"
MAX_CARDS = 6
# Texto para el modelo, no para el cliente.
UNAVAILABLE = "No se pudo mostrar ahora. Responde solo con texto y no inventes datos."
FALLBACK: tuple[str, list[ProductCard]] = (UNAVAILABLE, [])


class ShowProductCardsInput(BaseModel):
    skus: list[str] = Field(
        min_length=1, max_length=MAX_CARDS, description="Skus de las telas a mostrar, tal como los devolvió la consulta"
    )


def tool_show_product_cards(products: ProductService) -> BaseTool:
    """Tarjetas con datos de la base: el modelo solo elige cuáles."""

    @guarded(ProductsUnavailable, FALLBACK, logger, "tarjetas")
    async def show_product_cards(skus: list[str]) -> tuple[str, list[ProductCard]]:
        cards = await products.cards(skus)
        shown = [card.sku for card in cards]
        missing = [sku for sku in dict.fromkeys(skus) if sku not in shown]
        discarded = f" Descartados por no existir o no estar a la venta: {', '.join(missing)}." if missing else ""
        return f"Tarjetas mostradas: {', '.join(shown) or 'ninguna'}.{discarded}", cards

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
