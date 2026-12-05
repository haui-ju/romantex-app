from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from ..classifier.models import Intent

# Los caminos que todavía no tienen contenido propio; cada change posterior saca el suyo.
PLACEHOLDER_INTENTS = (Intent.RECOMMENDATION, Intent.CONTACT, Intent.OFF_TOPIC)


class _Definition(BaseModel):
    # `forbid` hace que una clave mal escrita en el YAML falle en lugar de ignorarse.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)


class Limits(_Definition):
    max_message_chars: int = Field(gt=0, le=10_000)


class Messages(_Definition):
    model_error: str = Field(min_length=1)
    understanding_status: str = Field(min_length=1)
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


class Policy(_Definition):
    version: int = Field(ge=1)
    limits: Limits
    rules: list[str] = []
    messages: Messages


class Behavior(_Definition):
    """Todo lo que define cómo se comporta el asistente: los prompts (de respuesta y de clasificación) y la política."""

    system_prompt: str = Field(min_length=1)
    classifier_prompt: str = Field(min_length=1)
    policy: Policy
