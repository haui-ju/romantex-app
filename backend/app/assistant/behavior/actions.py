import re
from typing import Literal, Self

from pydantic import Field, field_validator, model_validator

from .definition import Definition

PLACEHOLDER = re.compile(r"\{([^{}]*)\}")
_IDENTIFIER = r"^[a-z][a-z0-9_]*$"


class ActionParam(Definition):
    name: str = Field(pattern=_IDENTIFIER)
    type: Literal["number", "text"]
    description: str = Field(min_length=1)


class ActionDefinition(Definition):
    """Un botón permitido: lo que se ve, lo que envía y cuándo ofrecerlo."""

    id: str = Field(pattern=_IDENTIFIER)
    label: str = Field(min_length=1)
    prompt: str = Field(min_length=1)
    when: str = Field(min_length=1)
    params: list[ActionParam] = []

    @model_validator(mode="after")
    def _placeholders_match_the_params(self) -> Self:
        declared = [param.name for param in self.params]
        if len(set(declared)) != len(declared):
            raise ValueError(f"acción {self.id}: hay parámetros repetidos")
        used = set(PLACEHOLDER.findall(f"{self.label} {self.prompt}"))
        if used != set(declared):
            raise ValueError(
                f"acción {self.id}: label y prompt usan {sorted(used)} pero los parámetros declarados son "
                f"{sorted(declared)}"
            )
        return self


class ActionCatalog(Definition):
    """El contenido de actions.yaml."""

    actions: list[ActionDefinition] = Field(min_length=1)

    @field_validator("actions")
    @classmethod
    def _unique_ids(cls, actions: list[ActionDefinition]) -> list[ActionDefinition]:
        ids = [action.id for action in actions]
        repeated = sorted({action_id for action_id in ids if ids.count(action_id) > 1})
        if repeated:
            raise ValueError(f"ids repetidos: {', '.join(repeated)}")
        return actions
