import logging

from fastapi import APIRouter

from ..schemas.chat import ChatRequest, ChatResponse

logger = logging.getLogger("app.chat")
router = APIRouter(tags=["chat"])

FIXED_REPLY = "Hola, soy el asistente de ROMANTEX. Todavía estoy en construcción."


@router.post("/chat")
def chat(request: ChatRequest) -> ChatResponse:
    """Esqueleto: B8 lo reemplaza por el agente con respuesta en streaming."""
    # Solo la longitud: el texto del usuario no se escribe en los logs.
    logger.info("mensaje recibido (%d caracteres)", len(request.mensaje))
    return ChatResponse(respuesta=FIXED_REPLY)
