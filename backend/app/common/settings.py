from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, ValidationError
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
    # json para CloudWatch (una línea JSON por registro); text para leer en la terminal.
    log_format: Literal["json", "text"] = Field(default="json", alias="LOG_FORMAT")

    # Agente. Sin clave y sin modelo el servidor arranca igual, pero POST /chat responde 503.
    openai_api_key: SecretStr = Field(default=SecretStr(""), alias="OPENAI_API_KEY")
    # Ante un error pasajero de OpenAI (límite de uso, 5xx, corte de red) se reintenta con espera creciente.
    openai_max_retries: int = Field(default=2, ge=0, le=5, alias="OPENAI_MAX_RETRIES")
    # Segundos que se espera cada intento antes de darlo por perdido.
    openai_timeout_seconds: float = Field(default=30, ge=1, le=120, alias="OPENAI_TIMEOUT_SECONDS")
    answer_model: str = Field(default="", alias="ANSWER_MODEL")
    # Modelo pequeño y rápido que clasifica la intención; sin él no hay clasificador (el servidor arranca igual).
    router_model: str = Field(default="", alias="ROUTER_MODEL")
    # Moderación de la entrada con la API de OpenAI (gratuita); vacío la apaga.
    moderation_model: str = Field(default="omni-moderation-latest", alias="MODERATION_MODEL")
    # Consulta del catálogo (texto a SQL); sin estas variables el agente funciona, pero no consulta.
    sql_model: str = Field(default="", alias="SQL_MODEL")
    embedding_model: str = Field(default="", alias="EMBEDDING_MODEL")
    # Usuario app: lee el diccionario de datos.
    app_database_url: SecretStr = Field(default=SecretStr(""), alias="DATABASE_URL_APP")
    # Modelo falso solo para pruebas automáticas y ensayos de carga: nunca encendido en el uso normal.
    fake_llm: bool = Field(default=False, alias="FAKE_LLM")

    # Número de WhatsApp del asesor: solo dígitos con código de país y sin «+» (formato de wa.me). Vacío: sin derivar.
    whatsapp_number: str = Field(default="", alias="WHATSAPP_NUMBER", pattern=r"^(\d{8,15})?$")

    # Conexión de solo lectura con la que se ejecuta el SQL del asistente; lleva contraseña.
    sql_reader_database_url: SecretStr = Field(default=SecretStr(""), alias="DATABASE_URL_SQL_LECTOR")

    # LangSmith (solo desarrollo): trazas de cada ejecución del grafo, apagadas por defecto.
    langsmith_tracing: bool = Field(default=False, alias="LANGSMITH_TRACING")
    langsmith_api_key: SecretStr = Field(default=SecretStr(""), alias="LANGSMITH_API_KEY")
    langsmith_project: str = Field(default="romantex", alias="LANGSMITH_PROJECT")


def load_settings() -> ServerSettings:
    """Lee la configuración y, si es inválida, falla con un mensaje en español que nombra la variable."""
    try:
        return ServerSettings()
    except ValidationError as error:
        names = ", ".join(str(item["loc"][0]).upper() for item in error.errors())
        raise InvalidSettings(f"Configuración inválida en: {names}. Revisa backend/.env (ver .env.example).") from error
