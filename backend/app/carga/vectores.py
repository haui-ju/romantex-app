from collections.abc import Callable

from openai import OpenAI

MODELO = "text-embedding-3-small"
DIMENSIONES = 1536
TAMANO_LOTE = 100

Vectorizador = Callable[[list[str]], list[list[float]]]


class EmbeddingInvalido(Exception):
    pass


def vectorizador_openai(api_key: str) -> Vectorizador:
    cliente = OpenAI(api_key=api_key)

    def vectorizar(textos: list[str]) -> list[list[float]]:
        respuesta = cliente.embeddings.create(model=MODELO, input=textos)
        return [dato.embedding for dato in sorted(respuesta.data, key=lambda dato: dato.index)]

    return vectorizar


def calcular(textos: list[str], vectorizar: Vectorizador) -> list[list[float]]:
    vectores: list[list[float]] = []
    for inicio in range(0, len(textos), TAMANO_LOTE):
        vectores += vectorizar(textos[inicio:inicio + TAMANO_LOTE])
    if len(vectores) != len(textos) or any(len(vector) != DIMENSIONES for vector in vectores):
        raise EmbeddingInvalido(f"se esperaban {len(textos)} vectores de {DIMENSIONES} dimensiones")
    return vectores
