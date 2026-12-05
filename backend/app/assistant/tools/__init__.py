"""Lo que el modelo puede pedir: una tool por archivo y `registry.py` como único que las importa."""

from .query_catalog import QUERY_CATALOG
from .registry import INTERFACE_TOOLS, build_query_tools, build_recommendation_tools
from .show_actions import SHOW_ACTIONS, ActionButton
from .show_comparison_table import SHOW_COMPARISON_TABLE
from .show_product_cards import SHOW_PRODUCT_CARDS

__all__ = [
    "INTERFACE_TOOLS",
    "QUERY_CATALOG",
    "SHOW_ACTIONS",
    "SHOW_COMPARISON_TABLE",
    "SHOW_PRODUCT_CARDS",
    "ActionButton",
    "build_query_tools",
    "build_recommendation_tools",
]
