from ..database import connection
from ..settings import LoaderSettings
from . import files, repository


def seed(settings: LoaderSettings) -> bool:
    """Ejecuta la semilla SQL si la base de negocio está vacía; devuelve si la ejecutó.

    Va en una sola transacción: si algo falla, la base sigue vacía y se puede repetir.
    """
    settings.require("loader_database_url")
    scripts = files.read_seed(settings.catalog_dir)  # antes de abrir la transacción: sin archivos no se toca la base
    with connection.connect(settings.loader_database_url) as conn, conn.transaction():
        if not repository.is_empty(conn):
            return False
        for script in scripts:
            repository.run_script(conn, script)
        repository.align_sequences(conn)
        if settings.cdn_base_url:
            repository.prefix_image_urls(conn, settings.cdn_base_url)
    return True
