from fastapi import APIRouter, FastAPI
from fastapi.responses import HTMLResponse
from scalar_fastapi import get_scalar_api_reference


def build_docs_router(app: FastAPI) -> APIRouter:
    """Documentación interactiva con Scalar en /docs (Swagger y ReDoc están desactivados)."""
    router = APIRouter()

    @router.get("/docs", include_in_schema=False)
    def docs() -> HTMLResponse:
        return get_scalar_api_reference(openapi_url=app.openapi_url or "/openapi.json", title=app.title)

    return router
