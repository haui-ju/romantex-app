from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from .errors import HistoryUnavailable
from .factory import SINGLE_CONVERSATION_ID
from .schemas import MessagesResponse
from .service import ConversationService

router = APIRouter(tags=["conversaciones"])


def get_conversations(request: Request) -> ConversationService | None:
    return request.app.state.conversations


# Sin campos nulos, igual que el flujo SSE: el historial y el flujo tienen el mismo formato.
@router.get("/conversations/{conversation_id}/messages", response_model_exclude_none=True)
async def list_messages(
    conversation_id: int, conversations: Annotated[ConversationService | None, Depends(get_conversations)]
) -> MessagesResponse:
    """Los últimos mensajes de la conversación, en el formato de `useChat` (role y parts)."""
    if conversation_id != SINGLE_CONVERSATION_ID:
        raise HTTPException(status_code=404, detail="La conversación no existe")
    if conversations is None:
        return MessagesResponse(mensajes=[])
    try:
        return await conversations.messages()
    except HistoryUnavailable as error:
        raise HTTPException(status_code=503, detail="El historial no está disponible por ahora.") from error
