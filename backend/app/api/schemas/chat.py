from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    """Mensaje del usuario. Los nombres de campo son provisionales hasta el contrato formal (B10)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    mensaje: str = Field(min_length=1, description="Texto que escribió el cliente")


class ChatResponse(BaseModel):
    respuesta: str
