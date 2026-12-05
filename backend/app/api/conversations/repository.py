"""Lectura y escritura de chat.mensajes (db.md §5). El SQL es fijo: los valores viajan como parámetros."""

from typing import Any

import psycopg
from psycopg.types.json import Jsonb

from .errors import HistoryUnavailable

CONNECT_TIMEOUT_SECONDS = 5
MAX_MESSAGES = 100

_INSERT = "INSERT INTO chat.mensajes (conversacion_id, rol, partes) VALUES (%s, %s, %s) RETURNING id"
# Los más recientes primero para recortar, y se vuelven a ordenar del más viejo al más nuevo.
_LATEST = """
SELECT id, rol, partes FROM (
    SELECT id, rol, partes, creado_en FROM chat.mensajes
    WHERE conversacion_id = %s ORDER BY creado_en DESC, id DESC LIMIT %s
) recientes
ORDER BY creado_en, id
"""


async def insert_message(database_url: str, conversation_id: int, role: str, parts: list[dict[str, Any]]) -> int:
    """Guarda un mensaje y devuelve su id (la ejecución de una respuesta se enlaza con él)."""
    try:
        async with await psycopg.AsyncConnection.connect(
            database_url, connect_timeout=CONNECT_TIMEOUT_SECONDS, autocommit=True
        ) as conn:
            row = await (await conn.execute(_INSERT, (conversation_id, role, Jsonb(parts)))).fetchone()
    except psycopg.Error as error:
        # Sin el mensaje de la librería: puede traer el servidor y el usuario.
        raise HistoryUnavailable("No se pudo guardar el mensaje.") from error
    if row is None:  # un INSERT ... RETURNING siempre devuelve su fila; si no, algo está muy mal
        raise HistoryUnavailable("No se pudo guardar el mensaje.")
    return row[0]


async def latest_messages(database_url: str, conversation_id: int) -> list[tuple[int, str, list[dict[str, Any]]]]:
    """Los últimos mensajes de la conversación, del más viejo al más nuevo: (id, rol, partes)."""
    try:
        async with await psycopg.AsyncConnection.connect(database_url, connect_timeout=CONNECT_TIMEOUT_SECONDS) as conn:
            rows = await (await conn.execute(_LATEST, (conversation_id, MAX_MESSAGES))).fetchall()
    except psycopg.Error as error:
        raise HistoryUnavailable("No se pudo leer el historial.") from error
    return [(row[0], row[1], row[2]) for row in rows]
