import hashlib

from app.loader.maintenance.embeddings.client import DIMENSIONS


def fake_vector(text: str) -> list[float]:
    seed = hashlib.sha256(text.encode("utf-8")).digest()
    return [(seed[i % len(seed)] - 127.5) / 127.5 for i in range(DIMENSIONS)]


class FakeEmbedder:
    def __init__(self):
        self.calls = 0
        self.texts = 0

    def __call__(self, texts: list[str]) -> list[list[float]]:
        self.calls += 1
        self.texts += len(texts)
        return [fake_vector(text) for text in texts]
