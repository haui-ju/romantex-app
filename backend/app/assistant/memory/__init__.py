"""Memoria de corto plazo: el checkpointer de la conversación y las preferencias del cliente."""

from .checkpointer import Memory, build_memory
from .extractor import PreferenceExtractor, build_extractor
from .models import MAX_PREFERENCE_CHARS, MAX_PREFERENCES, Preferences, describe_preferences, merge_preferences

__all__ = [
    "MAX_PREFERENCES",
    "MAX_PREFERENCE_CHARS",
    "Memory",
    "PreferenceExtractor",
    "Preferences",
    "build_extractor",
    "build_memory",
    "describe_preferences",
    "merge_preferences",
]
