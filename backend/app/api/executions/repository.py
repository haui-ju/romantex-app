"""Escritura de chat.ejecuciones (db.md §5). El SQL es fijo: los valores viajan como parámetros."""

import psycopg

from .errors import ExecutionUnavailable
from .models import Execution

CONNECT_TIMEOUT_SECONDS = 5

_INSERT = """
INSERT INTO chat.ejecuciones (
    mensaje_id, intencion, sql_generado, sql_ok, reintentos, telas_mostradas, derivo_whatsapp, desde_cache,
    ms_primer_evento, ms_total, modelo_respuesta, tokens_entrada, tokens_salida, costo_usd,
    error
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""


async def insert_execution(database_url: str, message_id: int, execution: Execution) -> None:
    try:
        async with await psycopg.AsyncConnection.connect(
            database_url, connect_timeout=CONNECT_TIMEOUT_SECONDS, autocommit=True
        ) as conn:
            await conn.execute(
                _INSERT,
                (
                    message_id,
                    execution.intencion.value,
                    execution.sql_generado,
                    execution.sql_ok,
                    execution.reintentos,
                    execution.telas_mostradas,
                    execution.derivo_whatsapp,
                    execution.desde_cache,
                    execution.ms_primer_evento,
                    execution.ms_total,
                    execution.modelo_respuesta,
                    execution.tokens_entrada,
                    execution.tokens_salida,
                    execution.costo_usd,
                    execution.error,
                ),
            )
    except psycopg.Error as error:
        # Sin el mensaje de la librería: puede traer el servidor y el usuario.
        raise ExecutionUnavailable("No se pudo guardar la ejecución.") from error
