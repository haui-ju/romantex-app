import hashlib

from app.carga.vectores import DIMENSIONES


def vector_falso(texto: str) -> list[float]:
    semilla = hashlib.sha256(texto.encode("utf-8")).digest()
    return [(semilla[i % len(semilla)] - 127.5) / 127.5 for i in range(DIMENSIONES)]


class VectorizadorFalso:
    def __init__(self):
        self.llamadas = 0
        self.textos = 0

    def __call__(self, textos: list[str]) -> list[list[float]]:
        self.llamadas += 1
        self.textos += len(textos)
        return [vector_falso(texto) for texto in textos]
