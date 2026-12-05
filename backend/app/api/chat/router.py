import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse

from ...assistant.behavior import Behavior
from ..contract.events import STREAM_HEADER
from .schemas import ChatRequest
from .service import ChatService

logger = logging.getLogger("app.chat")
router = APIRouter(tags=["chat"])


def get_behavior(request: Request) -> Behavior:
    return request.app.state.behavior


def get_chat_service(request: Request, behavior: Annotated[Behavior, Depends(get_behavior)]) -> ChatService:
    """Entrega el servicio del agente, o 503 si el servidor arrancó sin agente configurado."""
    agent = request.app.state.agent
    if agent is None:
        raise HTTPException(status_code=503, detail="El asistente no está configurado todavía.")
    return ChatService(
        agent,
        behavior.policy.messages.model_error,
        request.app.state.conversations,
        request.app.state.executions,
        behavior.policy.pricing,
        request.app.state.contact_fallback,
        request.app.state.chat_turn,
    )


@router.post("/chat")
async def chat(
    request: ChatRequest,
    service: Annotated[ChatService, Depends(get_chat_service)],
    behavior: Annotated[Behavior, Depends(get_behavior)],
) -> StreamingResponse:
    """Responde en streaming (SSE) con el UI Message Stream Protocol; el formato está en api/contract."""
    # El máximo viene de policy.yaml, por eso no puede ser un max_length fijo en el schema.
    max_chars = behavior.policy.limits.max_message_chars
    if len(request.mensaje) > max_chars:
        raise HTTPException(status_code=422, detail=f"El mensaje es demasiado largo: máximo {max_chars} caracteres.")
    # Solo la longitud: el texto del usuario no se escribe en los logs.
    logger.info("mensaje recibido (%d caracteres)", len(request.mensaje))
    return StreamingResponse(
        service.stream_events(request.mensaje),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no", **STREAM_HEADER},
    )
