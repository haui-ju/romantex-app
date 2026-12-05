from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from ..classifier.models import Intent


class _Definition(BaseModel):
    # `forbid` hace que una clave mal escrita en el YAML falle en lugar de ignorarse.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)


class Limits(_Definition):
    max_message_chars: int = Field(gt=0, le=10_000)


class Messages(_Definition):
    model_error: str = Field(min_length=1)
    understanding_status: str = Field(min_length=1)
    # Lo que responde cada camino del grafo mientras no tenga contenido propio.
    placeholder_replies: dict[Intent, Annotated[str, Field(min_length=1)]]

    @field_validator("placeholder_replies")
    @classmethod
    def _one_reply_per_intent(cls, replies: dict[Intent, str]) -> dict[Intent, str]:
        missing = [intent.value for intent in Intent if intent not in replies]
        if missing:
            raise ValueError(f"falta la respuesta de: {', '.join(missing)}")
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
