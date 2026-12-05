from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ...assistant.intent import Intent


class Execution(BaseModel):
    """Una fila de chat.ejecuciones (db.md §5): cómo le fue al asistente en una respuesta."""

    model_config = ConfigDict(frozen=True)

    intencion: Intent
    sql_generado: str | None = None
    sql_ok: bool | None = None
    reintentos: int = Field(default=0, ge=0, le=2)
    telas_mostradas: list[int] = []
    derivo_whatsapp: bool = False
    # Lo llena B26 (caché); hasta entonces ninguna respuesta sale de ella.
    desde_cache: bool = False
    # Milisegundos hasta el primer texto de la respuesta; None si no hubo texto (solo botón de contacto).
    ms_primer_evento: int | None = None
    ms_total: int
    modelo_respuesta: str | None = None
    tokens_entrada: int | None = None
    tokens_salida: int | None = None
    costo_usd: Decimal | None = None
    # Tipo del error si la respuesta falló; sin su texto, que puede traer datos de la conexión.
    error: str | None = None
