from fastapi import APIRouter, HTTPException

from ..schemas.conversations import MessagesResponse

router = APIRouter(tags=["conversaciones"])

# Por ahora hay un único historial, la conversación 1 (solucion.md §7).
SINGLE_CONVERSATION_ID = 1


@router.get("/conversations/{conversation_id}/messages")
def list_messages(conversation_id: int) -> MessagesResponse:
    """Esqueleto: B24 lo hace real leyendo chat.mensajes."""
    if conversation_id != SINGLE_CONVERSATION_ID:
        raise HTTPException(status_code=404, detail="La conversación no existe")
    return MessagesResponse(mensajes=[])
