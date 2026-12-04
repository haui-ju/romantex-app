from ...database import connection
from ...settings import LoaderSettings
from . import repository
from .batching import compute_embeddings
from .client import Embedder, openai_embedder


def reembed(settings: LoaderSettings, embed: Embedder | None = None, force: bool = False) -> int:
    """Calcula el vector de los fragmentos sin vector (todos con `force`) y devuelve cuántos guardó."""
    settings.require("loader_database_url", "openai_api_key", "embedding_model")
    embed = embed or openai_embedder(settings.openai_api_key, settings.embedding_model)
    with connection.connect(settings.loader_database_url) as conn:
        fragments = repository.fragments_to_embed(conn, force)
        if not fragments:
            return 0
        # Todo se calcula antes de escribir: si el servicio falla, la base queda como estaba.
        vectors = compute_embeddings([text for _, text in fragments], embed)
        return repository.save_vectors(conn, fragments, vectors)
