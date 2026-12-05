"""Memoria de largo plazo: las preferencias del cliente en el Store de LangGraph, comunes a todas las conversaciones."""

from hashlib import sha256

from langgraph.store.base import BaseStore, Item

from .models import MAX_PREFERENCES

# Un único cliente por ahora, igual que la conversación 1.
NAMESPACE = ("cliente", "1")
TEXT_FIELD = "text"


def _key(text: str) -> str:
    """La misma frase con otra mayúscula es la misma preferencia."""
    return sha256(text.casefold().encode()).hexdigest()[:32]


class PreferenceStore:
    def __init__(self, store: BaseStore) -> None:
        self._store = store

    async def load(self, query: str) -> list[str]:
        """Las preferencias buscadas por significado con `query`, entregadas de la más vieja a la más nueva."""
        found = await self._store.asearch(NAMESPACE, query=query, limit=MAX_PREFERENCES)
        return [item.value[TEXT_FIELD] for item in _oldest_first(found)]

    async def save(self, preferences: list[str]) -> None:
        """Escribe las que cambiaron (cada escritura calcula su vector) y borra las más viejas que pasan el tope."""
        saved = {item.key: item.value[TEXT_FIELD] for item in await self._all()}
        for text in preferences:
            if saved.get(_key(text)) != text:
                await self._store.aput(NAMESPACE, _key(text), {TEXT_FIELD: text})
        for item in _oldest_first(await self._all())[:-MAX_PREFERENCES]:
            await self._store.adelete(NAMESPACE, item.key)

    async def _all(self) -> list[Item]:
        return list(await self._store.asearch(NAMESPACE, limit=2 * MAX_PREFERENCES))


def _oldest_first[Stored: Item](items: list[Stored]) -> list[Stored]:
    return sorted(items, key=lambda item: item.created_at)
