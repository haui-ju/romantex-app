import time
from collections import OrderedDict
from collections.abc import Callable


class TtlCache[V]:
    """Caché en memoria con expiración y tope de entradas.

    Corre dentro del lazo de eventos único del servidor, así que no necesita candados. El reloj se inyecta
    para probar el vencimiento sin esperar.
    """

    def __init__(self, ttl_seconds: float, max_entries: int, clock: Callable[[], float] = time.monotonic) -> None:
        self._ttl = ttl_seconds
        self._max = max_entries
        self._clock = clock
        # Del más antiguo al más nuevo: al llenarse se descarta el primero.
        self._items: OrderedDict[str, tuple[V, float]] = OrderedDict()

    def get(self, key: str) -> V | None:
        """El valor guardado, o None si no hay o ya venció (el vencido se descarta)."""
        entry = self._items.get(key)
        if entry is None:
            return None
        value, expires_at = entry
        if self._clock() >= expires_at:
            del self._items[key]
            return None
        return value

    def put(self, key: str, value: V) -> None:
        # Guardar de nuevo una clave la deja como la más nueva, con su vencimiento renovado.
        self._items.pop(key, None)
        self._items[key] = (value, self._clock() + self._ttl)
        while len(self._items) > self._max:
            self._items.popitem(last=False)

    def __len__(self) -> int:
        return len(self._items)
