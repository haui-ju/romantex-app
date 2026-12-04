from ..database import connection, introspection
from ..settings import LoaderSettings
from . import repository, source

# Las tablas de `negocio` se cargan con una carga genérica; `fragmentos` (la última de `TABLES`) va aparte.
NEGOCIO_TABLES = source.TABLES[:-1]


def load_catalog(settings: LoaderSettings) -> None:
    settings.require("loader_database_url")
    with connection.connect(settings.loader_database_url) as conn:
        expected = {
            table: introspection.loadable_columns(conn, source.SCHEMA_OF[table], table) for table in NEGOCIO_TABLES
        }
        source.validate_source(settings.catalog_dir, expected)
        with conn.transaction():
            for table in NEGOCIO_TABLES:
                repository.load_table(conn, table, settings)
            repository.load_fragments(conn, settings)
