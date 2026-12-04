"""Utilidades compartidas por las pruebas de integración."""

from pathlib import Path

import psycopg
import pytest

from . import database_env

# Catálogo real generado por la parte `data`; las pruebas que lo necesitan se omiten si no está.
REAL_CATALOG = Path(__file__).resolve().parents[3] / "data" / "salida"


def connect(server, user="carga"):
    return psycopg.connect(server.url(user, database_env.TEST_DATABASE), autocommit=True)


def seed_minimal_catalog(conn):
    conn.execute("INSERT INTO negocio.tipos_tejido VALUES (1, 'chenille', 'x')")
    conn.execute(
        "INSERT INTO negocio.telas (id, codigo, nombre, tipo_tejido_id, gramaje_gm2, ancho_cm, descripcion_corta) "
        "VALUES (1, 'CHN-PRE', 'Chenille Premium', 1, 340, 140, 'x')"
    )
    conn.execute("INSERT INTO negocio.colores VALUES (1, 'Rubí', 'rojo', '#9B1B30', 'oscuro')")
    conn.execute("INSERT INTO negocio.colores VALUES (2, 'Arena', 'beige', '#D8C3A5', 'claro')")


def insert_variant(conn, id_, color_id, sku):
    conn.execute(
        "INSERT INTO negocio.variantes VALUES (%s, %s, 1, %s, 10, 5, true, 'a', 'b', 'c', 'd', 'e')",
        [id_, sku, color_id],
    )


def count_rows(server: database_env.DatabaseServer, table: str) -> int:
    with connect(server) as conn:
        return conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]  # type: ignore[index]


def require_real_catalog() -> None:
    if not (REAL_CATALOG / "csv").is_dir():
        pytest.skip("falta data/salida/csv: genera el catálogo con la parte data")
