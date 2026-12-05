from urllib.parse import parse_qsl, quote, urlencode, urlsplit, urlunsplit

# Dimensiones de todos los vectores: van atadas a las columnas `vector(1536)` de la base y al modelo EMBEDDING_MODEL.
EMBEDDING_DIMENSIONS = 1536
# Las tablas de memoria viven en `chat`; el tipo `vector` de pgvector, en `public`.
MEMORY_SCHEMAS = "chat,public"


def url_with_schema(url: str, schema: str) -> str:
    """Agrega a la URL el `search_path` pedido."""
    parts = urlsplit(url)
    query = [*parse_qsl(parts.query), ("options", f"-c search_path={schema}")]
    return urlunsplit(parts._replace(query=urlencode(query, quote_via=quote)))
