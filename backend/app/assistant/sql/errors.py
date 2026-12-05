class RejectedSql(Exception):
    """La consulta no pasa el validador; el mensaje (en español) dice por qué."""


class SqlExecutionError(Exception):
    """La consulta validada no pudo ejecutarse; el mensaje no incluye datos de la conexión."""
