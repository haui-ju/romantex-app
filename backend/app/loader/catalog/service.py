from ..database import connection, introspection
from ..settings import LoaderSettings
from . import repository, source

# `fragmentos` no está: se escriben junto con su embedding en el paso `embeddings`.
TABLES_TO_LOAD = (*source.TABLES[:8], "documentos")


def load_catalog(settings: LoaderSettings) -> None:
    settings.require("loader_database_url")
    with connection.connect(settings.loader_database_url) as conn:
        expected = {
            table: introspection.loadable_columns(conn, source.SCHEMA_OF[table], table) for table in source.TABLES
        }
        source.validate_source(settings.catalog_dir, expected)
        with conn.transaction():
            for table in TABLES_TO_LOAD:
                repository.load_table(conn, table, settings)
