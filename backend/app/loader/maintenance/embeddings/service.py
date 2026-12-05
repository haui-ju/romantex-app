from ...database import connection
from ...settings import LoaderSettings
from ..dictionary import repository as dictionary
from ..dictionary.service import refresh_from_data, write_comments
from . import repository
from .batching import compute_embeddings
from .client import Embedder, openai_embedder


def reembed(settings: LoaderSettings, embed: Embedder | None = None, force: bool = False) -> int:
    """El paso que sigue a cualquier edición: valores desde los datos, vectores pendientes y comentarios.

    Calcula los vectores vacíos de las fichas y del diccionario (todos con `force`) y devuelve cuántos guardó.
    """
    settings.require("loader_database_url", "openai_api_key", "embedding_model")
    embed = embed or openai_embedder(settings.openai_api_key, settings.embedding_model)
    with connection.connect(settings.loader_database_url) as conn:
        # Primero, porque un valor nuevo en los datos deja pendiente el vector de su columna.
        refresh_from_data(conn)
        write_comments(conn)
        conn.commit()
        fragments = repository.fragments_to_embed(conn, force)
        rows = dictionary.pending(conn, force)
        texts = [text for _, text in fragments] + [row.text for row in rows]
        if not texts:
            return 0
        # Todo se calcula antes de escribir: si el servicio falla, los vectores quedan como estaban.
        vectors = compute_embeddings(texts, embed)
        with conn.transaction():
            saved = repository.save_vectors(conn, fragments, vectors[: len(fragments)])
            return saved + dictionary.save_vectors(conn, rows, vectors[len(fragments) :])
