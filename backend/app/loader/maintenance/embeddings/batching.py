from ....common.database import EMBEDDING_DIMENSIONS
from ...errors import InvalidEmbedding
from .client import Embedder

BATCH_SIZE = 100


def compute_embeddings(texts: list[str], embed: Embedder) -> list[list[float]]:
    """Vectoriza en lotes y comprueba que haya un vector de la dimensión esperada por texto."""
    vectors: list[list[float]] = []
    for start in range(0, len(texts), BATCH_SIZE):
        vectors += embed(texts[start : start + BATCH_SIZE])
    if len(vectors) != len(texts) or any(len(vector) != EMBEDDING_DIMENSIONS for vector in vectors):
        raise InvalidEmbedding(f"se esperaban {len(texts)} vectores de {EMBEDDING_DIMENSIONS} dimensiones")
    return vectors
