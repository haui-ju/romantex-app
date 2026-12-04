"""Errores de validación de Pydantic en español, para los archivos de datos que edita una persona."""

from pydantic import ValidationError
from pydantic_core import ErrorDetails

# Textos para los errores más comunes; el resto usa el mensaje de Pydantic.
_ERROR_TEXTS = {
    "extra_forbidden": "clave no permitida",
    "missing": "falta este campo",
    "string_too_short": "no puede estar vacío",
    "too_short": "no puede estar vacío",
    "enum": "valor no permitido",
    "value_error": "{error}",
    "greater_than": "debe ser mayor que {gt}",
    "less_than_equal": "debe ser como máximo {le}",
    "int_parsing": "debe ser un número entero",
    "string_type": "debe ser texto",
    "list_type": "debe ser una lista",
    "dict_type": "debe ser un bloque con claves",
    "model_type": "debe ser un bloque con claves",
}


def _describe(item: ErrorDetails) -> str:
    where = ".".join(str(part) for part in item["loc"]) or "(raíz)"
    template = _ERROR_TEXTS.get(item["type"])
    text = template.format(**item.get("ctx", {})) if template else item["msg"]
    return f"{where}: {text}"


def describe_errors(error: ValidationError) -> str:
    """Una frase «campo: problema» por cada error, separadas por punto y coma."""
    return "; ".join(_describe(item) for item in error.errors())
