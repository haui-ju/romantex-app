from fastapi import APIRouter

from .schemas import HealthResponse

router = APIRouter(tags=["salud"])


@router.get("/health")
def health() -> HealthResponse:
    """Responde sin tocar la base ni servicios externos: sirve al ALB para saber que el servidor vive."""
    return HealthResponse(estado="ok")
