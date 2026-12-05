from typing import Annotated

from pydantic import Field, field_validator

from ..intent import Intent
from .actions import ActionDefinition
from .definition import Definition

# Los caminos que todavía no tienen contenido propio; cada change posterior saca el suyo.
PLACEHOLDER_INTENTS = (Intent.OFF_TOPIC,)


class Limits(Definition):
    max_message_chars: int = Field(gt=0, le=10_000)


class Messages(Definition):
    model_error: str = Field(min_length=1)
    understanding_status: str = Field(min_length=1)
    querying_status: str = Field(min_length=1)
    # Avance que se ve mientras se buscan fichas para recomendar.
    searching_status: str = Field(min_length=1)
    # Camino de contacto: aviso, texto antes del botón, texto del botón y respuesta si no hay número de WhatsApp.
    contact_status: str = Field(min_length=1)
    contact_reply: str = Field(min_length=1)
    contact_button: str = Field(min_length=1)
    contact_unavailable: str = Field(min_length=1)
    # Lo que responden los caminos de PLACEHOLDER_INTENTS.
    placeholder_replies: dict[Intent, Annotated[str, Field(min_length=1)]]

    @field_validator("placeholder_replies")
    @classmethod
    def _exactly_the_placeholder_intents(cls, replies: dict[Intent, str]) -> dict[Intent, str]:
        missing = [intent.value for intent in PLACEHOLDER_INTENTS if intent not in replies]
        if missing:
            raise ValueError(f"falta la respuesta de: {', '.join(missing)}")
        # Una respuesta fija para un camino que ya redacta sería un texto que nadie ve.
        extra = [intent.value for intent in replies if intent not in PLACEHOLDER_INTENTS]
        if extra:
            raise ValueError(f"no admite respuesta fija: {', '.join(extra)}")
        return replies


class Policy(Definition):
    version: int = Field(ge=1)
    limits: Limits
    rules: list[str] = []
    messages: Messages


class Behavior(Definition):
    """Todo lo que define cómo se comporta el asistente: los prompts, la política y las acciones permitidas."""

    system_prompt: str = Field(min_length=1)
    classifier_prompt: str = Field(min_length=1)
    sql_prompt: str = Field(min_length=1)
    recommendation_prompt: str = Field(min_length=1)
    contact_prompt: str = Field(min_length=1)
    policy: Policy
    actions: list[ActionDefinition]
