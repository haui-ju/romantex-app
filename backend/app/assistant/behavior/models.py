from typing import Annotated

from pydantic import Field, field_validator

from ..intent import Intent
from .actions import ActionDefinition
from .definition import Definition

# Los caminos que responden un texto fijo, sin modelo: su texto no se puede manipular.
FIXED_REPLY_INTENTS = (Intent.OFF_TOPIC,)


class Limits(Definition):
    max_message_chars: int = Field(gt=0, le=10_000)
    # Cuántos mensajes recientes se envían al modelo; el estado guarda todos.
    history_messages: int = Field(default=10, ge=2, le=50)


class ModelPrice(Definition):
    """Dólares por millón de tokens de un modelo."""

    input_per_million: float = Field(ge=0)
    output_per_million: float = Field(ge=0)


class CachePolicy(Definition):
    """La caché de las consultas: cuánto vive un resultado y cuántos caben."""

    ttl_seconds: int = Field(default=3600, ge=1, le=86_400)
    max_entries: int = Field(default=256, ge=1, le=10_000)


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
    # Respuesta cuando la moderación marca el mensaje.
    moderated_reply: str = Field(min_length=1)
    # Lo que responden los caminos de FIXED_REPLY_INTENTS.
    fixed_replies: dict[Intent, Annotated[str, Field(min_length=1)]]

    @field_validator("fixed_replies")
    @classmethod
    def _exactly_the_fixed_reply_intents(cls, replies: dict[Intent, str]) -> dict[Intent, str]:
        missing = [intent.value for intent in FIXED_REPLY_INTENTS if intent not in replies]
        if missing:
            raise ValueError(f"falta la respuesta de: {', '.join(missing)}")
        # Una respuesta fija para un camino que ya redacta sería un texto que nadie ve.
        extra = [intent.value for intent in replies if intent not in FIXED_REPLY_INTENTS]
        if extra:
            raise ValueError(f"no admite respuesta fija: {', '.join(extra)}")
        return replies


class Policy(Definition):
    version: int = Field(ge=1)
    limits: Limits
    rules: list[str] = []
    messages: Messages
    # Precio por modelo para calcular el costo de cada respuesta; un modelo ausente deja el costo en NULL.
    pricing: dict[str, ModelPrice] = {}
    cache: CachePolicy = Field(default_factory=CachePolicy)


class Behavior(Definition):
    """Todo lo que define cómo se comporta el asistente: los prompts, la política y las acciones permitidas."""

    system_prompt: str = Field(min_length=1)
    classifier_prompt: str = Field(min_length=1)
    sql_prompt: str = Field(min_length=1)
    recommendation_prompt: str = Field(min_length=1)
    contact_prompt: str = Field(min_length=1)
    preferences_prompt: str = Field(min_length=1)
    policy: Policy
    actions: list[ActionDefinition]
