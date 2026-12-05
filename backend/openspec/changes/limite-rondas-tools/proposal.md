# Proposal

## Why

Un chat real («¿Qué telas rojas tienen?») terminó en `GraphRecursionError`: el modelo usó 4 rondas de tools (2 consultas, botones y tarjetas) y el grafo admite 3, porque presentar gasta del mismo cupo que consultar. Además, una respuesta fallida no queda en el historial ni en `chat.ejecuciones`, y los logs no dicen qué paso del grafo se ejecutó ni qué tools pidió el modelo.

## What Changes

- Las tools de datos conservan 3 rondas; botones, tarjetas y tabla dejan de gastarlas. Tope total: 6 rondas.
- Al modelo solo se le ofrece lo que aún puede usar.
- El turno en curso llega entero al modelo: hoy, con más de 10 mensajes, el recorte lo deja solo con el prompt.
- Una respuesta fallida se guarda en el historial y, si se conoce la intención, en `chat.ejecuciones` con `error`.
- Una línea de log por cada paso del grafo, sin texto del cliente.

## Capabilities

### New Capabilities

### Modified Capabilities
- `herramientas-agente`: límite de rondas.
- `historial-mensajes`: la respuesta fallida se guarda.
- `registro-ejecuciones`: fila para la respuesta fallida.
- `reintentos-openai`: deja de exigir que la respuesta fallida no se guarde.
- `logs-metricas`: traza de cada paso.
- `memoria-corto-plazo`: el turno en curso va entero.

## Impact

`app/assistant/agent/` (grafo y nodos), `app/assistant/tools/` (puerta), `app/api/chat/`, `app/api/executions/`, pruebas, `PATRON.md`. Sin cambios en la base (la columna `error` ya existe) ni en el contrato con el frontend.
