from pathlib import Path
from typing import Literal

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from .errors import InvalidSettings

BACKEND_DIR = Path(__file__).resolve().parents[2]


class ServerSettings(BaseSettings):
    """Configuración del servidor, leída de variables de entorno o de backend/.env (el entorno manda)."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        frozen=True,
        populate_by_name=True,
        str_strip_whitespace=True,
        extra="ignore",  # el .env se comparte con la carga y trae claves que el servidor no usa
    )

    cors_origin: str = Field(default="http://localhost:3000", alias="CORS_ORIGIN")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(default="INFO", alias="LOG_LEVEL")


def load_settings() -> ServerSettings:
    """Lee la configuración y, si es inválida, falla con un mensaje en español que nombra la variable."""
    try:
        return ServerSettings()
    except ValidationError as error:
        names = ", ".join(str(item["loc"][0]).upper() for item in error.errors())
        raise InvalidSettings(f"Configuración inválida en: {names}. Revisa backend/.env (ver .env.example).") from error
