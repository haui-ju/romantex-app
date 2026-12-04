from pydantic import BaseModel, ConfigDict, Field


class _Definition(BaseModel):
    # `forbid` hace que una clave mal escrita en el YAML falle en lugar de ignorarse.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)


class Limits(_Definition):
    max_message_chars: int = Field(gt=0, le=10_000)


class Messages(_Definition):
    model_error: str = Field(min_length=1)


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
