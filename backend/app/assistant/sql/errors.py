class RejectedSql(Exception):
    """La consulta no pasa el validador; el mensaje (en español) dice por qué."""


class SqlExecutionError(Exception):
    """La consulta validada no pudo ejecutarse; el mensaje no incluye datos de la conexión."""


class DatabaseUnavailable(SqlExecutionError):
    """No hay con qué ejecutar (falta la conexión o la base no responde): corregir el SQL no sirve."""
