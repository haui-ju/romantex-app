from pydantic import BaseModel, ConfigDict, Field

from ..intent import Intent


class Classification(BaseModel):
    """Salida estructurada que se le pide al modelo; el modelo la ve como el schema de una herramienta."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    intent: Intent = Field(description="La intención del mensaje del cliente")
