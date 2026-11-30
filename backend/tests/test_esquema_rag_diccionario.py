import psycopg
import pytest

from .test_esquema_negocio import conectar, sembrar_catalogo_minimo

pytestmark = pytest.mark.integracion

VECTOR_NULO = "array_fill(0::real, ARRAY[1536])::vector"


def insertar_documento(conn, id_, tela_id=1):
    conn.execute("INSERT INTO rag.documentos VALUES (%s, %s, 'Ficha técnica – X', 'hash')", [id_, tela_id])


def test_cada_tela_tiene_un_solo_documento(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        sembrar_catalogo_minimo(conn)
        insertar_documento(conn, 1)
        with pytest.raises(psycopg.errors.UniqueViolation):
            insertar_documento(conn, 2)


def test_el_texto_indexado_se_calcula_solo(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        sembrar_catalogo_minimo(conn)
        insertar_documento(conn, 1)
        conn.execute(
            f"INSERT INTO rag.fragmentos (id, documento_id, tela_id, seccion, contenido, embedding) "
            f"VALUES (1, 1, 1, 'usos', 'sofás resistentes a mascotas', {VECTOR_NULO})"
        )
        coincidencias = conn.execute(
            "SELECT count(*) FROM rag.fragmentos WHERE tsv @@ plainto_tsquery('spanish', 'mascota')"
        ).fetchone()[0]
    assert coincidencias == 1


def test_el_fragmento_exige_embedding_y_seccion_valida(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        sembrar_catalogo_minimo(conn)
        insertar_documento(conn, 1)
        with pytest.raises(psycopg.errors.NotNullViolation):
            conn.execute("INSERT INTO rag.fragmentos (id, documento_id, tela_id, seccion, contenido) VALUES (1, 1, 1, 'usos', 'x')")
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute(
                f"INSERT INTO rag.fragmentos (id, documento_id, tela_id, seccion, contenido, embedding) "
                f"VALUES (1, 1, 1, 'otra', 'x', {VECTOR_NULO})"
            )


def test_los_indices_de_busqueda_existen(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        indices = {fila[0] for fila in conn.execute("SELECT indexname FROM pg_indexes WHERE schemaname IN ('rag', 'diccionario_datos')")}
    assert {
        "fragmentos_embedding_idx", "fragmentos_tsv_idx", "fragmentos_tela_id_idx",
        "tablas_embedding_idx", "columnas_embedding_idx", "ejemplos_embedding_idx",
    } <= indices


def test_el_diccionario_no_repite_tablas(base_con_estructura):
    insertar = (
        "INSERT INTO diccionario_datos.tablas (esquema, nombre, descripcion, embedding) "
        f"VALUES ('negocio', 'v_catalogo', %s, {VECTOR_NULO})"
    )
    with conectar(base_con_estructura) as conn:
        conn.execute(insertar, ["x"])
        with pytest.raises(psycopg.errors.UniqueViolation):
            conn.execute(insertar, ["y"])
