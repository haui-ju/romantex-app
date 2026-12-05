"""Primer candado del SQL escrito por un modelo; el segundo son los permisos de sql_lector en la base.

Se revisa el árbol de la consulta, no su texto, y se parte de lo permitido: todo lo que no encaja se rechaza.
"""

import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError
from sqlglot.optimizer.normalize_identifiers import normalize_identifiers

from .errors import RejectedSql
from .models import ValidatedSql

MAX_ROWS = 200
ALLOWED_SCHEMA = "negocio"

# Escrituras, cambios de estructura, SELECT … INTO, FOR UPDATE y todo lo que sqlglot no sabe leer (Command).
_FORBIDDEN_NODES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Merge,
    exp.Create,
    exp.Drop,
    exp.Alter,
    exp.TruncateTable,
    exp.Copy,
    exp.Set,
    exp.Command,
    exp.Into,
    exp.Lock,
)
# Datos de la sesión y del servidor que sqlglot sí reconoce como funciones.
_SESSION_FUNCTIONS = (
    exp.CurrentUser,
    exp.SessionUser,
    exp.CurrentSchema,
    exp.CurrentDatabase,
    exp.CurrentVersion,
)
# PostgreSQL los acepta sin paréntesis, y entonces parecen columnas.
_SESSION_KEYWORDS = {"user", "current_user", "session_user", "current_role", "current_catalog", "current_schema"}


def _parse(text: str) -> exp.Query:
    try:
        statements = [
            statement
            for statement in sqlglot.parse(text, read="postgres")
            # Un comentario después del último «;» aparece como una sentencia vacía.
            if statement is not None and not isinstance(statement, exp.Semicolon)
        ]
    except SqlglotError as error:
        raise RejectedSql("No se pudo analizar la consulta.") from error
    if len(statements) != 1:
        raise RejectedSql("Se admite exactamente una consulta.")
    (statement,) = statements
    if not isinstance(statement, (exp.Select, exp.SetOperation)):
        raise RejectedSql("Solo se admiten consultas SELECT.")
    return statement


def _check_nodes(query: exp.Query) -> None:
    if query.find(*_FORBIDDEN_NODES):
        raise RejectedSql("La consulta solo puede leer: no puede escribir, crear, cambiar ni bloquear nada.")


def _check_functions(query: exp.Query) -> None:
    for function in query.find_all(exp.Func):
        # Anonymous es una función que sqlglot no conoce: ahí caen pg_sleep, set_config, query_to_xml, etc.
        if isinstance(function, exp.Anonymous):
            raise RejectedSql(f"Función no permitida: {function.name}.")
        if isinstance(function, _SESSION_FUNCTIONS) or function.sql_name().lower().startswith("pg_"):
            raise RejectedSql(f"Función no permitida: {function.sql_name().lower()}.")
    for column in query.find_all(exp.Column):
        if not column.table and not column.this.quoted and column.name in _SESSION_KEYWORDS:
            raise RejectedSql(f"Función no permitida: {column.name}.")
    for cast in query.find_all(exp.Cast):
        # Los tipos reg* (regclass, regrole…) consultan los catálogos del sistema.
        if cast.to.sql(dialect="postgres").lower().startswith("reg"):
            raise RejectedSql("Conversión de tipo no permitida.")


def _visible_ctes(node: exp.Expr) -> set[str]:
    """Nombres de WITH que `node` puede leer. Fuera de ese alcance, el mismo nombre sería una tabla real."""
    names: set[str] = set()
    child = node
    while (parent := child.parent) is not None:
        if isinstance(parent, exp.With):
            # Dentro de un WITH, cada parte ve las anteriores; a sí misma solo si es RECURSIVE.
            position = next(index for index, cte in enumerate(parent.expressions) if cte is child)
            end = position + 1 if parent.args.get("recursive") else position
            names.update(cte.alias for cte in parent.expressions[:end])
        else:
            clause = parent.args.get("with_")
            if clause is not None and clause is not child:
                names.update(cte.alias for cte in clause.expressions)
        child = parent
    return names


def _check_tables(query: exp.Query) -> None:
    for table in query.find_all(exp.Table):
        if not isinstance(table.this, exp.Identifier):
            raise RejectedSql("Solo se puede leer de tablas y vistas de negocio.")
        if table.db == ALLOWED_SCHEMA and not table.catalog:
            continue
        if not table.db and table.name in _visible_ctes(table):
            continue
        name = f"{table.db}.{table.name}" if table.db else table.name
        raise RejectedSql(f"Tabla no permitida: {name}. Solo se lee de {ALLOWED_SCHEMA}.<nombre>.")


def _limit_rows(query: exp.Query) -> None:
    """Deja un LIMIT de como máximo MAX_ROWS; uno menor se respeta."""
    clause = query.args.get("limit")
    # FETCH FIRST también limita; se reescribe como LIMIT porque con WITH TIES podría devolver de más.
    value = None
    if clause is not None:
        value = clause.args.get("count") if isinstance(clause, exp.Fetch) else clause.expression
    rows = MAX_ROWS
    if isinstance(value, exp.Literal) and not value.is_string and value.this.isdigit():
        rows = min(int(value.this), MAX_ROWS)
    query.set("limit", exp.Limit(expression=exp.Literal.number(rows)))


def validate(text: str) -> ValidatedSql:
    """Revisa la consulta y devuelve la versión que se puede ejecutar, o lanza RejectedSql."""
    # Como PostgreSQL: los nombres sin comillas no distinguen mayúsculas.
    query = normalize_identifiers(_parse(text), dialect="postgres")
    _check_nodes(query)
    _check_functions(query)
    _check_tables(query)
    _limit_rows(query)
    # Se ejecuta el SQL regenerado desde el árbol revisado, sin comentarios: no el texto original.
    return ValidatedSql(text=query.sql(dialect="postgres", comments=False))
