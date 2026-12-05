from collections.abc import Awaitable, Callable
from typing import Any

from .schemas import Message, MessagesResponse

# Los roles de la base y los del AI SDK (solucion.md §7).
ROLE_TO_DB = {"user": "usuario", "assistant": "asistente"}
ROLE_FROM_DB = {db: sdk for sdk, db in ROLE_TO_DB.items()}

Insert = Callable[[int, str, list[dict[str, Any]]], Awaitable[int]]
Latest = Callable[[int], Awaitable[list[tuple[int, str, list[dict[str, Any]]]]]]


class ConversationService:
    """Guarda y lee los mensajes de una conversación; no conoce la base: recibe las funciones del repositorio."""

    def __init__(self, conversation_id: int, insert: Insert, latest: Latest) -> None:
        self._conversation_id = conversation_id
        self._insert = insert
        self._latest = latest

    async def save(self, role: str, parts: list[dict[str, Any]]) -> int:
        """Guarda un mensaje con el rol del AI SDK (`user` o `assistant`) y devuelve su id."""
        return await self._insert(self._conversation_id, ROLE_TO_DB[role], parts)

    async def messages(self) -> MessagesResponse:
        rows = await self._latest(self._conversation_id)
        return MessagesResponse(
            mensajes=[
                Message.model_validate({"id": str(row_id), "role": ROLE_FROM_DB[role], "parts": parts})
                for row_id, role, parts in rows
            ]
        )
