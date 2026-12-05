"""SQL seguro: valida una consulta de lectura y la ejecuta con el usuario de solo lectura."""

from .errors import DatabaseUnavailable, RejectedSql, SqlExecutionError
from .executor import execute
from .models import QueryResult, ValidatedSql
from .validator import validate

__all__ = [
    "DatabaseUnavailable",
    "QueryResult",
    "RejectedSql",
    "SqlExecutionError",
    "ValidatedSql",
    "execute",
    "validate",
]
