from collections.abc import Callable

from openai import OpenAI

MODEL = "text-embedding-3-small"
DIMENSIONS = 1536

Embedder = Callable[[list[str]], list[list[float]]]


def openai_embedder(api_key: str) -> Embedder:
    client = OpenAI(api_key=api_key)

    def embed(texts: list[str]) -> list[list[float]]:
        response = client.embeddings.create(model=MODEL, input=texts)
        # La API no garantiza el orden: se ordena por índice para alinear texto y vector.
        return [item.embedding for item in sorted(response.data, key=lambda item: item.index)]

    return embed
