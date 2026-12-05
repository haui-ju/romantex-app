import pytest

from app.assistant.cache import TtlCache, normalize_key


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def test_a_saved_value_comes_back_until_it_expires():
    clock = Clock()
    cache: TtlCache[str] = TtlCache(ttl_seconds=3600, max_entries=10, clock=clock)
    cache.put("a", "uno")
    clock.now = 3599
    assert cache.get("a") == "uno"
    clock.now = 3600
    assert cache.get("a") is None
    assert len(cache) == 0  # el vencido se descarta al preguntar


def test_a_missing_key_gives_none():
    assert TtlCache[str](60, 10).get("nada") is None


def test_saving_again_renews_the_expiry_and_replaces_the_value():
    clock = Clock()
    cache: TtlCache[str] = TtlCache(ttl_seconds=100, max_entries=10, clock=clock)
    cache.put("a", "viejo")
    clock.now = 90
    cache.put("a", "nuevo")
    clock.now = 150
    assert cache.get("a") == "nuevo"


def test_when_full_the_oldest_is_dropped_and_the_total_never_exceeds_the_maximum():
    cache: TtlCache[int] = TtlCache(ttl_seconds=60, max_entries=2)
    for number, key in enumerate("abc"):
        cache.put(key, number)
    assert (cache.get("a"), cache.get("b"), cache.get("c")) == (None, 1, 2)
    assert len(cache) == 2


def test_a_value_that_was_just_saved_again_is_the_newest():
    cache: TtlCache[int] = TtlCache(ttl_seconds=60, max_entries=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 3)  # ahora «b» es el más antiguo
    cache.put("c", 4)
    assert (cache.get("a"), cache.get("b"), cache.get("c")) == (3, None, 4)


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("¿Qué telas rojas tienen?", "que telas ROJAS tienen?"),
        ("  tela   para\tsofá ", "tela para sofa"),
        ("Cortina OPACA", "cortina opaca"),
        ("tela, para sofá!", "tela para sofa"),
    ],
)
def test_questions_that_differ_only_in_case_accents_or_spaces_share_a_key(first, second):
    assert normalize_key(first) == normalize_key(second)


def test_different_questions_do_not_share_a_key():
    assert normalize_key("telas rojas") != normalize_key("telas azules")
