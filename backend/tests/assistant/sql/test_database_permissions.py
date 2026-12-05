"""El segundo candado: lo que la base niega a sql_lector aunque el validador fallara."""

import psycopg
import pytest

from ...support.database_env import TEST_DATABASE

pytestmark = pytest.mark.integration


def count_fabrics(server) -> int:
    with psycopg.connect(server.url("carga", TEST_DATABASE)) as conn:
        return conn.execute("SELECT count(*) FROM negocio.telas").fetchone()[0]


@pytest.mark.parametrize(
    "attack",
    [
        "INSERT INTO negocio.fibras (nombre) VALUES ('x')",
        "UPDATE negocio.telas SET ancho_cm = 1",
        "DELETE FROM negocio.telas",
        "DROP TABLE negocio.telas CASCADE",
        "SELECT * FROM chat.mensajes",
        "SELECT * FROM rag.fragmentos",
    ],
)
def test_the_reader_cannot_write_nor_read_other_schemas(catalog, attack):
    before = count_fabrics(catalog)
    denied = (psycopg.errors.InsufficientPrivilege, psycopg.errors.ReadOnlySqlTransaction)
    with psycopg.connect(catalog.url("sql_lector", TEST_DATABASE), autocommit=True) as conn, pytest.raises(denied):
        conn.execute(attack)
    assert count_fabrics(catalog) == before


def test_turning_off_read_only_still_does_not_allow_writing(catalog):
    # La sesión puede quitarse el «solo lectura»; lo que no puede es darse permisos.
    with psycopg.connect(catalog.url("sql_lector", TEST_DATABASE), autocommit=True) as conn:
        conn.execute("SET default_transaction_read_only = off")
        with pytest.raises(psycopg.errors.InsufficientPrivilege):
            conn.execute("DELETE FROM negocio.telas")
