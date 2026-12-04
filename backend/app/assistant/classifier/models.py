from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Intent(StrEnum):
    """Lo que el cliente quiere lograr. Los valores son los de chat.ejecuciones.intencion (db.md), en español."""

    DATA_QUERY = "consulta"
    RECOMMENDATION = "recomendacion"
    CONTACT = "contacto"
    OFF_TOPIC = "fuera_de_tema"


class Classification(BaseModel):
    """Salida estructurada que se le pide al modelo; el modelo la ve como el schema de una herramienta."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    intent: Intent = Field(description="La intención del mensaje del cliente")
