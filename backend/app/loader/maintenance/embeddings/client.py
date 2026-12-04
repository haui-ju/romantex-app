from collections.abc import Callable

from openai import OpenAI

# Dimensiones del vector: van atadas a `vector(1536)` de db/02-rag.sql y db/03-diccionario-datos.sql.
# Un modelo con otras dimensiones exige cambiar esas columnas. El nombre del modelo viene de EMBEDDING_MODEL.
DIMENSIONS = 1536

Embedder = Callable[[list[str]], list[list[float]]]


def openai_embedder(api_key: str, model: str) -> Embedder:
    client = OpenAI(api_key=api_key)

    def embed(texts: list[str]) -> list[list[float]]:
        response = client.embeddings.create(model=model, input=texts)
        # La API no garantiza el orden: se ordena por índice para alinear texto y vector.
        return [item.embedding for item in sorted(response.data, key=lambda item: item.index)]

    return embed
