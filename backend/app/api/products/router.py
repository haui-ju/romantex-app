import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from .errors import CatalogReadFailed
from .schemas import ProductResponse, ProductsResponse
from .service import CatalogReader

logger = logging.getLogger("app.products")
router = APIRouter(tags=["catálogo"])

UNAVAILABLE = "El catálogo no está disponible por ahora."


def get_catalog(request: Request) -> CatalogReader:
    """La lectura del catálogo, o 503 sin base: una lista vacía diría que no hay telas."""
    catalog = request.app.state.catalog
    if catalog is None:
        raise HTTPException(status_code=503, detail=UNAVAILABLE)
    return catalog


def _unavailable(error: CatalogReadFailed) -> HTTPException:
    logger.warning("catálogo no disponible: %s", error)
    return HTTPException(status_code=503, detail=UNAVAILABLE)


@router.get("/products")
async def list_products(catalog: Annotated[CatalogReader, Depends(get_catalog)]) -> ProductsResponse:
    """Las telas a la venta con sus colores; los filtros se aplican en el navegador."""
    try:
        return await catalog.products()
    except CatalogReadFailed as error:
        raise _unavailable(error) from error


@router.get("/products/{sku}")
async def get_product(sku: str, catalog: Annotated[CatalogReader, Depends(get_catalog)]) -> ProductResponse:
    """El detalle de una variante: tela, otros colores, ficha completa y créditos de la foto."""
    try:
        product = await catalog.product(sku)
    except CatalogReadFailed as error:
        raise _unavailable(error) from error
    if product is None:
        raise HTTPException(status_code=404, detail="Esa tela no existe o no está a la venta.")
    return product
