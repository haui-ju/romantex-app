# Proposal

## Why

`app/assistant/` creció un change tras otro y cuesta encontrar las cosas: hay paquetes que se importan en círculo (`agent` ↔ `classifier`, `agent` ↔ `tools`, `behavior` ↔ `classifier`), la consulta al catálogo está repartida entre `tools/catalog.py` y `text_to_sql/`, todos los nodos viven en `graph.py` y desde fuera se entra a los archivos internos de cada paquete. Faltan once changes del backend: conviene ordenar antes de sumar más.

## What Changes

- **Cajas con puerta:** cada paquete de `assistant/` publica en su `__init__.py` lo que se puede usar; desde fuera no se importan sus archivos internos.
- **Una sola dirección de dependencias,** sin círculos: las piezas compartidas (`intent.py`, `llm.py`, `progress.py`) salen de los paquetes que causaban los círculos.
- **Un archivo por nodo** en `agent/nodes/`; `graph.py` solo conecta.
- **La consulta al catálogo en una sola caja:** `tools/catalog/`, con la tool, el texto a SQL y su evaluación.
- **Una prueba de arquitectura** falla si alguien se salta una puerta o crea un círculo.
- **BREAKING (comandos):** `app.assistant.text_to_sql` pasa a `app.assistant.tools.catalog`, y su evaluación a `app.assistant.tools.catalog.evaluation`.
- **Sin cambios de comportamiento:** mismo grafo, mismas respuestas, mismos textos y misma base.
- **Fuera de alcance:** `api/` (salvo sus imports), `loader/`, `core/`, `common/`, `evals/`, `behavior-agent/`, `db/` y funciones nuevas.

## Capabilities

### New Capabilities

### Modified Capabilities
- `calidad-codigo`: límites entre paquetes del asistente, comprobados por una prueba.
- `texto-a-sql`: cambia el comando para probarlo a mano.
- `evaluacion-texto-a-sql`: cambia el comando de la evaluación.

## Impact

- **Código:** `app/assistant/` completo, imports de `app/api/chat/` y `app/main.py`, y `tests/assistant/` (se mueven igual que el código).
- **Documentos:** README, `PATRON.md`, `pasos-app.md` y los apuntes de `../../../temp/`.
- **Dependencias, base de datos, contrato y costo:** sin cambios.
