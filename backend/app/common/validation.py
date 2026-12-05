"""Errores de validación de Pydantic en español: los de los archivos que edita una persona y los de la API."""

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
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
    "model_attributes_type": "debe ser un objeto JSON",
    "json_invalid": "el cuerpo no es un JSON válido",
}


def _message(item: ErrorDetails) -> str:
    template = _ERROR_TEXTS.get(item["type"])
    return template.format(**item.get("ctx", {})) if template else item["msg"]


def _describe(item: ErrorDetails) -> str:
    where = ".".join(str(part) for part in item["loc"]) or "(raíz)"
    return f"{where}: {_message(item)}"


def describe_errors(error: ValidationError) -> str:
    """Una frase «campo: problema» por cada error, separadas por punto y coma."""
    return "; ".join(_describe(item) for item in error.errors())


async def spanish_validation_error(_: Request, error: RequestValidationError) -> JSONResponse:
    """El 422 de FastAPI con la misma forma, con `msg` en español."""
    detail = [{**item, "msg": _message(item)} for item in error.errors()]
    return JSONResponse({"detail": jsonable_encoder(detail)}, status_code=422)
