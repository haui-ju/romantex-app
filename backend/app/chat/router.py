import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse

from .schemas import ChatRequest
from .service import ChatService

logger = logging.getLogger("app.chat")
router = APIRouter(tags=["chat"])


def get_chat_service(request: Request) -> ChatService:
    """Entrega el servicio del agente, o 503 si el servidor arrancó sin agente configurado."""
    agent = request.app.state.agent
    if agent is None:
        raise HTTPException(status_code=503, detail="El asistente no está configurado todavía.")
    return ChatService(agent)


@router.post("/chat")
async def chat(request: ChatRequest, service: Annotated[ChatService, Depends(get_chat_service)]) -> StreamingResponse:
    """Responde en streaming (SSE). El formato de los eventos es provisional hasta B10."""
    # Solo la longitud: el texto del usuario no se escribe en los logs.
    logger.info("mensaje recibido (%d caracteres)", len(request.mensaje))
    return StreamingResponse(
        service.stream_events(request.mensaje),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
