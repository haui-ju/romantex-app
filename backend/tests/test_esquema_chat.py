import psycopg
import pytest

from . import entorno_bd
from .test_esquema_negocio import conectar

pytestmark = pytest.mark.integracion


def test_existe_la_conversacion_inicial_aunque_se_ejecute_dos_veces(base_con_estructura):
    entorno_bd.ejecutar_sql_backend(base_con_estructura)
    with conectar(base_con_estructura) as conn:
        filas = conn.execute("SELECT id, usuario_id FROM chat.conversaciones").fetchall()
    assert filas == [(1, 1)]


def test_la_ejecucion_exige_un_mensaje_existente(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        with pytest.raises(psycopg.errors.ForeignKeyViolation):
            conn.execute("INSERT INTO chat.ejecuciones (mensaje_id, intencion) VALUES (999, 'consulta')")


def test_una_ejecucion_por_mensaje_con_valores_validos(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        mensaje = conn.execute(
            "INSERT INTO chat.mensajes (conversacion_id, rol, partes) VALUES (1, 'asistente', '[]') RETURNING id"
        ).fetchone()[0]
        conn.execute("INSERT INTO chat.ejecuciones (mensaje_id, intencion) VALUES (%s, 'consulta')", [mensaje])
        with pytest.raises(psycopg.errors.UniqueViolation):
            conn.execute("INSERT INTO chat.ejecuciones (mensaje_id, intencion) VALUES (%s, 'consulta')", [mensaje])
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute("UPDATE chat.ejecuciones SET intencion = 'otra' WHERE mensaje_id = %s", [mensaje])


def test_el_mensaje_valida_el_rol(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute("INSERT INTO chat.mensajes (conversacion_id, rol, partes) VALUES (1, 'otro', '[]')")
