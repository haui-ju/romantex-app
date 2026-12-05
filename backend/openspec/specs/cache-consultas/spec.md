# cache-consultas Specification

## Purpose
Evitar repetir el embedding, la generación de SQL y la consulta a la base cuando se vuelve a pedir lo mismo, sin servir nunca una respuesta armada para otro contexto de conversación.

## Requirements

### Requirement: Caché de la consulta del catálogo
La consulta del catálogo SHALL guardar en memoria el resultado de una pregunta respondida con éxito, con la pregunta normalizada como clave, y SHALL devolverlo sin llamar a ningún modelo ni a la base mientras no expire. La normalización SHALL ignorar mayúsculas, tildes y espacios repetidos.

#### Scenario: Misma pregunta dos veces
- **WHEN** se consulta «¿Qué telas rojas tienen?» y luego «que telas ROJAS tienen»
- **THEN** la segunda no genera SQL ni consulta la base y devuelve las mismas filas

#### Scenario: Pregunta distinta
- **WHEN** se consulta una pregunta cuya forma normalizada no está en la caché
- **THEN** se genera y ejecuta el SQL como siempre

### Requirement: Caché de la búsqueda de fichas
La búsqueda de fichas SHALL guardar sus resultados con clave igual a la necesidad normalizada más los filtros y el límite, de modo que la misma necesidad con otro filtro (por ejemplo, apto para mascotas) no comparta resultado.

#### Scenario: Misma necesidad con otro filtro
- **WHEN** se busca «tela para sofá» sin filtros y luego con `pet_friendly`
- **THEN** la segunda búsqueda no sale de la caché

### Requirement: Lo que no se guarda
La caché SHALL NOT guardar un resultado cuando la consulta agotó sus intentos, falló o la base no estaba disponible, y SHALL NOT guardar respuestas completas del asistente.

#### Scenario: Consulta fallida
- **WHEN** los tres intentos de SQL fallan
- **THEN** la misma pregunta vuelve a intentarse completa la próxima vez

### Requirement: Expiración y tamaño
Un resultado guardado SHALL expirar al cumplirse `cache.ttl_seconds` de `policy.yaml` (3 600 por defecto) y la caché SHALL guardar como máximo `cache.max_entries` resultados, descartando primero los más antiguos.

#### Scenario: Entrada vencida
- **WHEN** pasa más de una hora desde que se guardó un resultado
- **THEN** la misma pregunta se consulta de nuevo y el resultado nuevo reemplaza al vencido

#### Scenario: Caché llena
- **WHEN** se guarda un resultado con la caché llena
- **THEN** se descarta el más antiguo y el total no supera el máximo
