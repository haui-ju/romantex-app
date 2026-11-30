import psycopg
import pytest

from . import entorno_bd

pytestmark = pytest.mark.integracion


def conectar(servidor, usuario="carga"):
    return psycopg.connect(servidor.url(usuario, entorno_bd.BASE_PRUEBAS), autocommit=True)


def sembrar_catalogo_minimo(conn):
    conn.execute("INSERT INTO negocio.tipos_tejido VALUES (1, 'chenille', 'x')")
    conn.execute(
        "INSERT INTO negocio.telas (id, codigo, nombre, tipo_tejido_id, gramaje_gm2, ancho_cm, descripcion_corta) "
        "VALUES (1, 'CHN-PRE', 'Chenille Premium', 1, 340, 140, 'x')"
    )
    conn.execute("INSERT INTO negocio.colores VALUES (1, 'Rubí', 'rojo', '#9B1B30', 'oscuro')")
    conn.execute("INSERT INTO negocio.colores VALUES (2, 'Arena', 'beige', '#D8C3A5', 'claro')")


def insertar_variante(conn, id_, color_id, sku):
    conn.execute(
        "INSERT INTO negocio.variantes VALUES (%s, %s, 1, %s, 10, 5, true, 'a', 'b', 'c', 'd', 'e')", [id_, sku, color_id]
    )


def test_las_tablas_y_la_vista_existen(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        tablas = {fila[0] for fila in conn.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='negocio'")}
    assert tablas == {"tipos_tejido", "telas", "fibras", "tela_fibras", "usos", "tela_usos", "colores", "variantes", "v_catalogo"}


def test_rechaza_una_combinacion_tela_color_repetida(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        sembrar_catalogo_minimo(conn)
        insertar_variante(conn, 1, 1, "CHN-PRE-RUBI")
        with pytest.raises(psycopg.errors.UniqueViolation):
            insertar_variante(conn, 2, 1, "OTRO-SKU")


def test_rechaza_un_hex_invalido(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        with pytest.raises(psycopg.errors.CheckViolation):
            conn.execute("INSERT INTO negocio.colores VALUES (9, 'Malo', 'rojo', 'rojo', 'medio')")


def test_la_vista_une_los_datos_planos(base_con_estructura):
    with conectar(base_con_estructura) as conn:
        sembrar_catalogo_minimo(conn)
        conn.execute("INSERT INTO negocio.fibras VALUES (1, 'poliéster'), (2, 'algodón')")
        conn.execute("INSERT INTO negocio.tela_fibras VALUES (1, 1, 85), (1, 2, 15)")
        conn.execute("INSERT INTO negocio.usos VALUES (1, 'tapicería')")
        conn.execute("INSERT INTO negocio.tela_usos VALUES (1, 1)")
        insertar_variante(conn, 1, 1, "CHN-PRE-RUBI")
        fila = conn.execute("SELECT sku, tela, color, familia, fibras, usos FROM negocio.v_catalogo").fetchone()
    assert fila == ("CHN-PRE-RUBI", "Chenille Premium", "Rubí", "rojo", "85 % poliéster, 15 % algodón", ["tapicería"])


def test_el_sql_se_puede_ejecutar_dos_veces(base_con_estructura):
    entorno_bd.ejecutar_sql_backend(base_con_estructura)
