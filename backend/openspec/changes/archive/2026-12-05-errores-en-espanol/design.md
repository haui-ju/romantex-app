# Design

## Context

`common/validation.py` ya traduce los errores de los archivos de datos.

## Goals / Non-Goals

**Goals:** mensajes en español. **Non-Goals:** traducir 404 y 405 ni cambiar la forma del error.

## Decisions

Un manejador de `RequestValidationError` que reutiliza la tabla de textos.

## Risks / Trade-offs

- [Un tipo de error sin texto propio sale en inglés] → los del cuerpo de `POST /chat` están cubiertos por la prueba.
