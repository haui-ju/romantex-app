import pytest

from app.loader.embeddings import batching, client
from app.loader.errors import InvalidEmbedding

from ..support.fakes import FakeEmbedder


def test_texts_are_sent_in_batches_of_one_hundred():
    fake = FakeEmbedder()
    result = batching.compute_embeddings([f"texto {i}" for i in range(250)], fake)
    assert fake.calls == 3 and len(result) == 250


def test_each_vector_has_1536_dimensions():
    assert all(len(v) == 1536 for v in batching.compute_embeddings(["a", "b"], FakeEmbedder()))


def test_a_different_dimension_is_rejected():
    with pytest.raises(InvalidEmbedding):
        batching.compute_embeddings(["a"], lambda texts: [[0.0] * 10 for _ in texts])


def test_the_model_is_fixed():
    assert client.MODEL == "text-embedding-3-small" and client.DIMENSIONS == 1536
