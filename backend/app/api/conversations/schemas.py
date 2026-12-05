from typing import Annotated, Literal

from pydantic import BaseModel, Field

from ..contract.parts import (
    ActionsPart,
    ComparisonTablePart,
    ContactPart,
    ProductCardsPart,
    TextPart,
)

# Las partes que se guardan: el aviso de avance (`data-status`) es transitorio y no está aquí.
StoredPart = Annotated[
    TextPart | ProductCardsPart | ComparisonTablePart | ContactPart | ActionsPart, Field(discriminator="type")
]


class Message(BaseModel):
    """Un mensaje con los nombres del AI SDK: se pasa tal cual a `useChat` como mensaje inicial."""

    id: str
    role: Literal["user", "assistant"]
    parts: list[StoredPart]


class MessagesResponse(BaseModel):
    mensajes: list[Message]
