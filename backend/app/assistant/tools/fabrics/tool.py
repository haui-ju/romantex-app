import logging

from langchain_core.tools import BaseTool, StructuredTool
from langgraph.config import get_stream_writer
from pydantic import BaseModel, Field

from ...products import ProductCard, ProductService, ProductsUnavailable
from ...progress import Progress
from ...search import FabricMatch, SearchFilters, SearchService, SearchUnavailable

logger = logging.getLogger("app.tools")

SEARCH_FABRICS = "search_fabrics"
MAX_FABRICS = 5
SECTIONS_PER_FABRIC = 2
# Textos para el modelo, no para el cliente: él los explica con sus palabras.
NO_FABRICS = "La búsqueda no encontró telas que cumplan eso. No inventes ninguna."
UNAVAILABLE = "La búsqueda de telas no está disponible en este momento. No inventes datos."


class SearchFabricsInput(BaseModel):
    need: str = Field(
        min_length=1,
        max_length=500,
        description="La necesidad o el uso, en positivo y sin negaciones (por ejemplo «tela opaca para cortinas»)",
    )
    pet_friendly: bool = Field(default=False, description="Solo telas aptas para mascotas")
    outdoor: bool = Field(default=False, description="Solo telas aptas para exterior")
    stain_resistant: bool = Field(default=False, description="Solo telas antimanchas")
    water_repellent: bool = Field(default=False, description="Solo telas repelentes al agua")
    max_price: float | None = Field(default=None, gt=0, description="Precio máximo en soles por metro")


def _describe(position: int, match: FabricMatch, variants: list[ProductCard]) -> str:
    sections = "\n".join(f"  {section.name}: {section.content}" for section in match.sections[:SECTIONS_PER_FABRIC])
    # Los skus son lo que el modelo necesita para pedir tarjetas o una tabla.
    colors = "; ".join(f"{card.sku} ({card.color}, S/ {card.price_per_meter:.2f})" for card in variants)
    listing = f"\n  variantes: {colors}" if colors else ""
    return f"{position}. {match.name}\n{sections}{listing}"


async def _variants(products: ProductService | None, matches: list[FabricMatch]) -> dict[int, list[ProductCard]]:
    if products is None:
        return {}
    try:
        return await products.of_fabrics([match.fabric_id for match in matches])
    except ProductsUnavailable as error:
        # Sin skus la recomendación sigue valiendo: solo no habrá tarjetas.
        logger.warning("variantes no disponibles: %s", error)
        return {}


def build_search_fabrics(service: SearchService, status_label: str, products: ProductService | None = None) -> BaseTool:
    """La tool de recomendación: busca fichas y las devuelve para que el modelo las lea y descarte."""

    async def search_fabrics(
        need: str,
        pet_friendly: bool = False,
        outdoor: bool = False,
        stain_resistant: bool = False,
        water_repellent: bool = False,
        max_price: float | None = None,
    ) -> str:
        get_stream_writer()(Progress(label=status_label))
        filters = SearchFilters(
            pet_friendly=pet_friendly,
            outdoor=outdoor,
            stain_resistant=stain_resistant,
            water_repellent=water_repellent,
            max_price=max_price,
        )
        try:
            matches = await service.search(need, filters, MAX_FABRICS)
        except SearchUnavailable as error:
            logger.warning("búsqueda no disponible: %s", error)
            return UNAVAILABLE
        if not matches:
            return NO_FABRICS
        variants = await _variants(products, matches)
        return "\n".join(
            _describe(position, match, variants.get(match.fabric_id, []))
            for position, match in enumerate(matches, start=1)
        )

    return StructuredTool.from_function(
        coroutine=search_fabrics,
        name=SEARCH_FABRICS,
        description=(
            "Busca en las fichas de las telas de ROMANTEX las que mejor responden a un uso o necesidad. "
            "Devuelve fichas candidatas: léelas y descarta las que no encajen antes de recomendar."
        ),
        args_schema=SearchFabricsInput,
    )
