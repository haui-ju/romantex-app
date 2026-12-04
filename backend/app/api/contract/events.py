"""Eventos del flujo de POST /chat (UI Message Stream Protocol del AI SDK, SSE).

Toda la forma del protocolo vive aquí: si el AI SDK cambia de versión mayor, solo se toca este archivo.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .parts import ActionsPart, ComparisonTablePart, ContactPart, ProductCardsPart, StatusPart

# Cabecera que el AI SDK exige a un backend propio para reconocer el flujo.
STREAM_HEADER = {"x-vercel-ai-ui-message-stream": "v1"}
DONE = "data: [DONE]\n\n"


class _Event(BaseModel):
    # En Python van en snake_case; al serializar salen con el nombre del protocolo (camelCase).
    model_config = ConfigDict(extra="forbid", frozen=True)


class StartEvent(_Event):
    type: Literal["start"] = "start"
    message_id: str = Field(serialization_alias="messageId")


class StartStepEvent(_Event):
    type: Literal["start-step"] = "start-step"


class TextStartEvent(_Event):
    type: Literal["text-start"] = "text-start"
    id: str


class TextDeltaEvent(_Event):
    type: Literal["text-delta"] = "text-delta"
    id: str
    delta: str


class TextEndEvent(_Event):
    type: Literal["text-end"] = "text-end"
    id: str


class ErrorEvent(_Event):
    type: Literal["error"] = "error"
    error_text: str = Field(serialization_alias="errorText")


class FinishStepEvent(_Event):
    type: Literal["finish-step"] = "finish-step"


class FinishEvent(_Event):
    type: Literal["finish"] = "finish"
    finish_reason: Literal["stop", "error"] | None = Field(default=None, serialization_alias="finishReason")


# Las partes data-* ya tienen la forma de un evento (type, id, data, transient): se emiten tal cual.
Event = (
    StartEvent
    | StartStepEvent
    | TextStartEvent
    | TextDeltaEvent
    | TextEndEvent
    | ErrorEvent
    | FinishStepEvent
    | FinishEvent
    | ProductCardsPart
    | ComparisonTablePart
    | ActionsPart
    | ContactPart
    | StatusPart
)


def to_sse(event: Event) -> str:
    """Una línea SSE `data: <json>` más la línea en blanco; UTF-8 sin escapar los acentos."""
    return f"data: {event.model_dump_json(by_alias=True, exclude_none=True)}\n\n"
