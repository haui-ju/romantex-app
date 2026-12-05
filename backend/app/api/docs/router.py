from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from scalar_fastapi import get_scalar_api_reference

from ...core.scalar.config import SCALAR_OPTIONS

router = APIRouter()


@router.get("/docs", include_in_schema=False)
def docs(request: Request) -> HTMLResponse:
    """Documentación interactiva con Scalar (Swagger y ReDoc están desactivados)."""
    app = request.app
    return get_scalar_api_reference(openapi_url=app.openapi_url, title=app.title, **SCALAR_OPTIONS)
