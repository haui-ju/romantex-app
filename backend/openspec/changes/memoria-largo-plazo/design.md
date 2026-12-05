# Design

## Context

`learn` extrae preferencias y las deja en `state["preferences"]`; `ModelNode` las envía como datos. `langgraph-checkpoint-postgres` 3.2.1, ya instalada, trae `AsyncPostgresStore`.

## Goals / Non-Goals

**Goals:** que una preferencia vuelva en otro hilo.

**Non-Goals:** varios usuarios, borrar preferencias desde la interfaz, migrar las del hilo actual, corregir los errores del agente aplazados.

## Decisions

**1. Un ítem por preferencia** en el espacio `("cliente", "1")`, con clave derivada del texto sin mayúsculas y `value = {"text": ...}`, indexado por `text` con 1536 dimensiones. Máximo 10; salen las más viejas.

**2. Nodo `recall`** entre `classify` y los caminos de consulta y recomendación: busca con el mensaje como consulta y deja el resultado en `state["preferences"]`, que se reescribe en cada mensaje. `ModelNode` no cambia. *Descartado:* leer en `ModelNode`, que repetiría la llamada en cada ronda.

**3. La memoria sigue siendo una sola caja.** `Memory.open()` entrega checkpointer y Store sobre el mismo pool. El grafo recibe un servicio de preferencias (`load`, `save`) hecho en `assistant/memory/`.

**4. `search_path=chat,public`:** el tipo `vector` está fuera de `chat`.

**5. Fallar no rompe el chat:** si leer o guardar falla, se responde sin preferencias y queda en el log. Sin `EMBEDDING_MODEL` no hay Store.

## Risks / Trade-offs

- [Una llamada de embeddings más por mensaje: algo de latencia y costo] → `solucion.md` pide búsqueda por embeddings; la traza muestra cuánto tarda `recall`.
- [Con 10 preferencias como máximo, buscar por similitud solo las ordena] → se acepta; el valor aparece con más datos.
- [Se pierden las preferencias actuales del hilo] → son de pruebas.
