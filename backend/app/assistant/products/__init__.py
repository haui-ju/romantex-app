"""Variantes del catálogo por sku: tarjetas y tabla comparativa con datos de la base."""

from .errors import ProductsUnavailable
from .factory import build_products
from .models import Comparison, ComparisonRow, ProductCard, Variant
from .repository import CURRENCY, ON_SALE
from .service import ProductService

__all__ = [
    "CURRENCY",
    "ON_SALE",
    "Comparison",
    "ComparisonRow",
    "ProductCard",
    "ProductService",
    "ProductsUnavailable",
    "Variant",
    "build_products",
]
