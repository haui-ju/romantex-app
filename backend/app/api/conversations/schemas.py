from typing import Literal

from pydantic import BaseModel


class Message(BaseModel):
    id: int
    rol: Literal["user", "assistant"]
    contenido: str


class MessagesResponse(BaseModel):
    mensajes: list[Message]
