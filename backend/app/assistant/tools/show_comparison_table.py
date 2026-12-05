import logging

from langchain_core.tools import BaseTool, StructuredTool
from pydantic import BaseModel, Field

from ..products import Comparison, ProductService, ProductsUnavailable
from .base import guarded

logger = logging.getLogger("app.tools")

SHOW_COMPARISON_TABLE = "show_comparison_table"
MIN_COMPARED, MAX_COMPARED = 2, 4
# Texto para el modelo, no para el cliente.
UNAVAILABLE = "No se pudo mostrar ahora. Responde solo con texto y no inventes datos."
FALLBACK: tuple[str, Comparison | None] = (UNAVAILABLE, None)


class ShowComparisonTableInput(BaseModel):
    skus: list[str] = Field(
        min_length=MIN_COMPARED,
        max_length=MAX_COMPARED,
        description="Skus de las telas a comparar, tal como los devolvió la consulta",
    )


def tool_show_comparison_table(products: ProductService) -> BaseTool:
    """Tabla comparativa con filas fijas y datos de la base."""

    @guarded(ProductsUnavailable, FALLBACK, logger, "tabla")
    async def show_comparison_table(skus: list[str]) -> tuple[str, Comparison | None]:
        table = await products.comparison(skus)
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
