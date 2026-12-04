from ..catalog import source
from ..database import connection
from ..settings import LoaderSettings
from . import repository
from .batching import compute_embeddings
from .client import Embedder, openai_embedder


def compute_fragment_embeddings(settings: LoaderSettings, embed: Embedder | None = None) -> int:
    """Calcula los embeddings de las fichas que cambiaron y devuelve cuántas fichas se recalcularon."""
    settings.require("loader_database_url", "openai_api_key", "embedding_model")
    embed = embed or openai_embedder(settings.openai_api_key, settings.embedding_model)
    fragments_of: dict[str, list[dict[str, str]]] = {}
    for fragment in source.read_rows(settings.catalog_dir, "fragmentos"):
        fragments_of.setdefault(fragment["documento_id"], []).append(fragment)
    with connection.connect(settings.loader_database_url) as conn:
        pending = [
            document
            for document in source.read_rows(settings.catalog_dir, "documentos")
            if not repository.is_current(conn, document, len(fragments_of.get(document["id"], [])))
        ]
        # Un solo cálculo en lotes para todas las fichas pendientes; luego se reparte por documento.
        texts = [f["contenido"] for d in pending for f in fragments_of[d["id"]]]
        vectors = iter(compute_embeddings(texts, embed)) if texts else iter(())
        for document in pending:
            fragments = fragments_of[document["id"]]
            repository.replace_fragments(conn, document, fragments, [next(vectors) for _ in fragments])
    return len(pending)
