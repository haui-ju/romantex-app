from pydantic import BaseModel, ConfigDict


class Progress(BaseModel):
    """Aviso de avance que un nodo emite por el flujo "custom"; quien lee el flujo decide cómo mostrarlo."""

    model_config = ConfigDict(frozen=True)

    label: str
