import psycopg
import pytest

from .test_esquema_negocio import conectar, insertar_variante, sembrar_catalogo_minimo

pytestmark = pytest.mark.integracion


@pytest.fixture()
def catalogo(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        sembrar_catalogo_minimo(conn)
        insertar_variante(conn, 1, 1, "CHN-PRE-RUBI")
    return base_con_estructura


def test_app_lee_el_catalogo_y_no_lo_modifica(catalogo):
    with conectar(catalogo, "app") as conn:
        assert conn.execute("SELECT count(*) FROM negocio.v_catalogo").fetchone()[0] == 1
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("DELETE FROM negocio.telas")


def test_app_lee_rag_y_diccionario_pero_no_los_escribe(catalogo):
    with conectar(catalogo, "app") as conn:
        conn.execute("SELECT count(*) FROM rag.fragmentos")
        conn.execute("SELECT count(*) FROM diccionario_datos.ejemplos")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("DELETE FROM rag.documentos")


def test_app_lee_y_escribe_el_historial(catalogo):
    with conectar(catalogo, "app") as conn:
        conn.execute("INSERT INTO chat.mensajes (conversacion_id, rol, partes) VALUES (1, 'usuario', '[]')")
        conn.execute("UPDATE chat.mensajes SET partes = '[{}]'")
        assert conn.execute("SELECT count(*) FROM chat.mensajes").fetchone()[0] == 1
        conn.execute("DELETE FROM chat.mensajes")


def test_sql_lector_lee_el_catalogo_y_no_ve_el_resto(catalogo):
    with conectar(catalogo, "sql_lector") as conn:
        assert conn.execute("SELECT count(*) FROM negocio.v_catalogo").fetchone()[0] == 1
        for consulta in ("SELECT 1 FROM chat.mensajes", "SELECT 1 FROM rag.documentos", "SELECT 1 FROM diccionario_datos.tablas"):
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                conn.execute(consulta)


def test_una_tabla_creada_despues_en_chat_es_accesible_para_app(catalogo):
    with conectar(catalogo, "carga") as conn:
        conn.execute("CREATE TABLE chat.checkpoints_prueba (id serial PRIMARY KEY, dato text)")
    with conectar(catalogo, "app") as conn:
        conn.execute("INSERT INTO chat.checkpoints_prueba (dato) VALUES ('x')")
        assert conn.execute("SELECT dato FROM chat.checkpoints_prueba").fetchone() == ("x",)
