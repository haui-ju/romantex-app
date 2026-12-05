from pydantic import BaseModel, ConfigDict, Field

MAX_MESSAGE_CHARS = 300
MAX_REASON_CHARS = 80


class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class ContactSummary(_Model):
    """Lo que el modelo redacta a partir de la consulta del cliente."""

    reason: str = Field(min_length=1, description="El motivo de la consulta en pocas palabras")
    message: str = Field(
        min_length=1, description="Mensaje en primera persona, listo para enviar a un asesor por WhatsApp"
    )


class ContactLink(_Model):
    """El botón de WhatsApp ya armado; viaja por el flujo igual que el aviso de avance."""

    label: str
    url: str
    reason: str
