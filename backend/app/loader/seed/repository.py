import psycopg

from ..database.queries import dynamic_sql

# Tablas de `negocio` con `id` de identidad: la semilla inserta con `id` explícito y no mueve su secuencia.
IDENTITY_TABLES = (
    "negocio.tipos_tejido", "negocio.fibras", "negocio.usos", "negocio.colores", "negocio.telas",
    "negocio.variantes",
)  # fmt: skip
IMAGE_COLUMNS = ("imagen_miniatura_url", "imagen_url")


def is_empty(conn: psycopg.Connection) -> bool:
    row = conn.execute("SELECT NOT EXISTS (SELECT 1 FROM negocio.telas)").fetchone()
    return bool(row and row[0])


def dictionary_is_empty(conn: psycopg.Connection) -> bool:
    row = conn.execute("SELECT NOT EXISTS (SELECT 1 FROM diccionario_datos.tablas)").fetchone()
    return bool(row and row[0])


def run_script(conn: psycopg.Connection, script: str) -> None:
    # Sin parámetros psycopg admite varias sentencias en un `execute`; el SQL sale de un archivo del repositorio.
    conn.execute(dynamic_sql(script))


def align_sequences(conn: psycopg.Connection) -> None:
    """Deja cada secuencia en el mayor `id`, para que un `INSERT` sin `id` no choque con la semilla."""
    for table in IDENTITY_TABLES:
        conn.execute(
            dynamic_sql(
                f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), (SELECT max(id) FROM {table})) "
                f"WHERE EXISTS (SELECT 1 FROM {table})"
            )
        )


def prefix_image_urls(conn: psycopg.Connection, cdn_base_url: str) -> None:
    """Antepone la base de la CDN a las rutas relativas de imagen; las URL completas no se tocan."""
    assignments = ", ".join(f"{column} = %s || '/' || {column}" for column in IMAGE_COLUMNS)
    conn.execute(
        dynamic_sql(f"UPDATE negocio.variantes SET {assignments} WHERE imagen_url !~ '^https?://'"),
        [cdn_base_url] * len(IMAGE_COLUMNS),
    )
