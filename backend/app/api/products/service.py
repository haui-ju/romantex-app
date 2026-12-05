from collections.abc import Awaitable, Callable
from itertools import groupby

from ...assistant.products import CURRENCY
from .repository import Row
from .schemas import (
    Credit,
    Fabric,
    FabricDetail,
    ListedFabric,
    OtherColor,
    ProductResponse,
    ProductsResponse,
    SheetSection,
    Variant,
    VariantDetail,
)

ListVariants = Callable[[], Awaitable[list[Row]]]
FindFabric = Callable[[str], Awaitable[tuple[list[Row], Row, list[Row]] | None]]


def _pick(model: type[Fabric] | type[Variant] | type[OtherColor], row: Row) -> Row:
    """Las columnas de la fila que se llaman igual que los campos del modelo."""
    return {name: row[name] for name in model.model_fields if name in row}


def _fabric(model: type[Fabric], row: Row) -> Row:
    return {**_pick(model, row), "codigo": row["codigo_tela"], "nombre": row["tela"], "usos": row["usos"] or []}


def _variant(row: Row) -> Row:
    return {**_pick(Variant, row), "moneda": CURRENCY}


class CatalogReader:
    """Arma las respuestas del catálogo; no conoce la base: recibe las funciones del repositorio."""

    def __init__(self, list_variants: ListVariants, find_fabric: FindFabric) -> None:
        self._list = list_variants
        self._find = find_fabric

    async def products(self) -> ProductsResponse:
        # Las filas vienen ordenadas por tela: cada grupo consecutivo es una tela con sus colores.
        groups = (list(rows) for _, rows in groupby(await self._list(), key=lambda row: row["tela_id"]))
        return ProductsResponse(
            telas=[
                ListedFabric.model_validate({**_fabric(Fabric, rows[0]), "variantes": [_variant(row) for row in rows]})
                for rows in groups
            ]
        )

    async def product(self, sku: str) -> ProductResponse | None:
        found = await self._find(sku)
        if found is None:
            return None
        variants, credit, sheet = found
        chosen = next(row for row in variants if row["sku"] == sku)
        return ProductResponse(
            tela=FabricDetail.model_validate(_fabric(FabricDetail, chosen)),
            variante=VariantDetail.model_validate({**_variant(chosen), "credito": Credit.model_validate(credit)}),
            otros_colores=[OtherColor.model_validate(_pick(OtherColor, row)) for row in variants if row is not chosen],
            ficha=[SheetSection.model_validate(section) for section in sheet],
        )
