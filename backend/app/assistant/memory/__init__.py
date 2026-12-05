"""La memoria del agente: la conversación (checkpointer) y las preferencias del cliente (Store)."""

from .checkpointer import Memory, OpenedMemory, build_memory
from .extractor import PreferenceExtractor, build_extractor
from .models import MAX_PREFERENCE_CHARS, MAX_PREFERENCES, Preferences, describe_preferences, merge_preferences
from .store import PreferenceStore

__all__ = [
    "MAX_PREFERENCES",
    "MAX_PREFERENCE_CHARS",
    "Memory",
    "OpenedMemory",
    "PreferenceStore",
    "PreferenceExtractor",
    "Preferences",
    "build_extractor",
    "build_memory",
    "describe_preferences",
    "merge_preferences",
]
