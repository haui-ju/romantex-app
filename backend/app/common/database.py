from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit


def url_with_schema(url: str, schema: str) -> str:
    """Agrega a la URL el `search_path` del esquema: ahí viven las tablas del checkpointer."""
    parts = urlsplit(url)
    query = [*parse_qsl(parts.query), ("options", f"-c search_path={schema}")]
    return urlunsplit(parts._replace(query=urlencode(query, quote_via=quote)))
