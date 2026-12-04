from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit

from langgraph.checkpoint.postgres import PostgresSaver

from ...settings import LoaderSettings


def url_with_schema(url: str, schema: str) -> str:
    """Agrega a la URL el `search_path` del esquema, para que `setup()` cree ahí sus tablas."""
    parts = urlsplit(url)
    query = [*parse_qsl(parts.query), ("options", f"-c search_path={schema}")]
    return urlunsplit(parts._replace(query=urlencode(query, quote_via=quote)))


def create_tables(settings: LoaderSettings) -> None:
    settings.require("loader_database_url")
    with PostgresSaver.from_conn_string(url_with_schema(settings.loader_database_url, "chat")) as saver:
        saver.setup()
