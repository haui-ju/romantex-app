import psycopg
import pytest

from ...support import database_env


@pytest.fixture(scope="module")
def catalog(server):
    """La base de pruebas con los esquemas reales y dos telas; devuelve el servidor."""
    database_env.reset_schemas(server)
    database_env.run_backend_sql(server)
    with psycopg.connect(server.url("carga", database_env.TEST_DATABASE)) as conn:
        conn.execute("INSERT INTO negocio.tipos_tejido (id, nombre) VALUES (1, 'plano')")
        conn.execute(
            "INSERT INTO negocio.telas (id, codigo, nombre, tipo_tejido_id, gramaje_gm2, ancho_cm, descripcion_corta)"
            " VALUES (1, 'LIN', 'Lino', 1, 200, 150, 'Fresco'), (2, 'DRI', 'Drill', 1, 250, 150, 'Resistente')"
        )
    return server
