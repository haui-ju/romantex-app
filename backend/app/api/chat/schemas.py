from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    """Mensaje del usuario. El frontend envía solo el último mensaje (prepareSendMessagesRequest) como `mensaje`."""

    model_config = ConfigDict(str_strip_whitespace=True)

    mensaje: str = Field(min_length=1, description="Texto que escribió el cliente")
