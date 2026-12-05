import psycopg

from .errors import DatabaseUnavailable, SqlExecutionError
from .models import QueryResult, ValidatedSql

CONNECT_TIMEOUT_SECONDS = 5


async def execute(query: ValidatedSql, database_url: str) -> QueryResult:
    """Corre una consulta ya validada con el usuario de solo lectura; una conexión corta por consulta."""
    if not database_url:
        raise DatabaseUnavailable("Falta DATABASE_URL_SQL_LECTOR: sin ella no se puede consultar el catálogo.")
    try:
        connection = await psycopg.AsyncConnection.connect(database_url, connect_timeout=CONNECT_TIMEOUT_SECONDS)
    except psycopg.Error as error:
        # Mensaje fijo: el de la librería puede traer el servidor y el usuario.
        raise DatabaseUnavailable("No se pudo conectar a la base de datos.") from error
    async with connection:
        # El rol ya es de solo lectura; se repite aquí por si la URL apuntara a otro usuario.
        await connection.set_read_only(True)
        try:
            # El SQL no es texto del cliente sin revisar: es el que regeneró el validador.
            cursor = await connection.execute(query.text)  # type: ignore[arg-type]
            rows = await cursor.fetchall()
        except psycopg.errors.QueryCanceled as error:
            raise SqlExecutionError("La consulta tardó demasiado y se canceló.") from error
        except psycopg.Error as error:
            # Solo el mensaje principal de PostgreSQL («no existe la columna…»): sirve para corregir la consulta.
            detail = error.diag.message_primary or type(error).__name__
            raise SqlExecutionError(f"La base rechazó la consulta: {detail}") from error
    columns = [column.name for column in cursor.description or []]
    return QueryResult(columns=columns, rows=[list(row) for row in rows])
