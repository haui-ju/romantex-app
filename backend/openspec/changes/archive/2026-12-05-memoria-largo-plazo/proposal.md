# Proposal

## Why

Las preferencias del cliente («tiene gatos») viven en el estado del hilo: solo las recuerda esa conversación. `solucion.md` pide moverlas a `PostgresStore`, con búsqueda por embeddings, para que sobrevivan entre conversaciones.

## What Changes

- Las preferencias se guardan en `PostgresStore` (tablas `store` y `store_vectors` en `chat`).
- Un paso `recall` las lee antes de responder una consulta o una recomendación; `learn` guarda las nuevas.
- El comando `checkpointer` de la carga crea también las tablas del Store.
- Las preferencias que hoy están en el estado del hilo no se migran: son datos de prueba locales.

## Capabilities

### New Capabilities
- `memoria-largo-plazo`: preferencias del cliente que sobreviven entre conversaciones.

### Modified Capabilities
- `memoria-corto-plazo`: las preferencias dejan de ser parte de lo que el hilo conserva.

## Impact

`app/assistant/memory/`, `app/assistant/agent/`, `app/main.py`, `app/loader/maintenance/checkpointer/`, `app/common/database.py`, `db.md`, `solucion.md`, pruebas. Cada consulta o recomendación suma una llamada de embeddings. Sin dependencias nuevas.
