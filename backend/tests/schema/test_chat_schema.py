import psycopg
import pytest

from ..support import database_env
from ..support.helpers import connect

pytestmark = pytest.mark.integration


def test_initial_conversation_exists_even_if_run_twice(database_with_schema):
    database_env.run_backend_sql(database_with_schema)
    with connect(database_with_schema) as conn:
        rows = conn.execute("SELECT id, usuario_id FROM chat.conversaciones").fetchall()
    assert rows == [(1, 1)]


def test_execution_requires_an_existing_message(database_with_schema):
    with connect(database_with_schema) as conn, pytest.raises(psycopg.errors.ForeignKeyViolation):
        conn.execute("INSERT INTO chat.ejecuciones (mensaje_id, intencion) VALUES (999, 'consulta')")


def test_one_execution_per_message_with_valid_values(database_with_schema):
    with connect(database_with_schema) as conn:
        mensaje = conn.execute(
            "INSERT INTO chat.mensajes (conversacion_id, rol, partes) VALUES (1, 'asistente', '[]') RETURNING id"
        ).fetchone()[0]
        conn.execute("INSERT INTO chat.ejecuciones (mensaje_id, intencion) VALUES (%s, 'consulta')", [mensaje])
        with pytest.raises(psycopg.errors.UniqueViolation):
            conn.execute("INSERT INTO chat.ejecuciones (mensaje_id, intencion) VALUES (%s, 'consulta')", [mensaje])
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute("UPDATE chat.ejecuciones SET intencion = 'otra' WHERE mensaje_id = %s", [mensaje])


def test_message_validates_the_role(database_with_schema):
    with connect(database_with_schema) as conn, pytest.raises(psycopg.errors.CheckViolation):
        conn.execute("INSERT INTO chat.mensajes (conversacion_id, rol, partes) VALUES (1, 'otro', '[]')")
