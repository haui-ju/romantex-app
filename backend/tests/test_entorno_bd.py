import psycopg
import pytest

from . import entorno_bd

pytestmark = pytest.mark.integracion


def test_la_base_de_pruebas_tiene_los_cuatro_esquemas_de_carga(base_vacia):
    with psycopg.connect(base_vacia.url("carga", entorno_bd.BASE_PRUEBAS)) as conn:
        filas = conn.execute(
            "SELECT nspname, pg_get_userbyid(nspowner) FROM pg_namespace WHERE nspname = ANY(%s) ORDER BY 1",
            [list(entorno_bd.ESQUEMAS)],
        ).fetchall()
    assert filas == [(e, "carga") for e in sorted(entorno_bd.ESQUEMAS)]


def test_el_usuario_del_archivo_se_lee_de_la_primera_linea(tmp_path):
    con_usuario = tmp_path / "02.sql"
    con_usuario.write_text("-- usuario: app\nSELECT 1;\n")
    sin_usuario = tmp_path / "01.sql"
    sin_usuario.write_text("SELECT 1;\n")
    assert entorno_bd.usuario_del_archivo(con_usuario) == "app"
    assert entorno_bd.usuario_del_archivo(sin_usuario) == "carga"
