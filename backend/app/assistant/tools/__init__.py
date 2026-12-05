"""Lo que el modelo puede pedir."""

from .actions import SHOW_ACTIONS, ActionButton
from .catalog import CatalogService, build_catalog
from .interface import SHOW_COMPARISON_TABLE, SHOW_PRODUCT_CARDS
from .registry import build_query_tools, build_recommendation_tools

__all__ = [
    "SHOW_ACTIONS",
    "SHOW_COMPARISON_TABLE",
    "SHOW_PRODUCT_CARDS",
    "ActionButton",
    "CatalogService",
    "build_catalog",
    "build_query_tools",
    "build_recommendation_tools",
]
