# Proposal

## Why

Pruebas reales mostraron que cortar una respuesta, o enviar dos mensajes a la vez, deja pedidos de tool sin resultado en la memoria y OpenAI rechaza (400) todos los mensajes siguientes. Además: consultas respondidas sin consultar el catálogo, el botón de comparar descartado, avisos de Pydantic y de LangGraph, y preferencias repetidas o pasajeras.

## What Changes

- El historial que va al modelo nunca lleva pedidos sin resultado; los turnos se atienden de uno en uno; un corte del cliente queda en el log.
- La primera llamada de una consulta está obligada a usar una tool de datos.
- El parámetro de un botón admite 160 caracteres.
- Salida estructurada con `function_calling` y tipo del estado declarado en el serializador.
- Solo se guardan preferencias duraderas y que no estuvieran.

## Capabilities

### New Capabilities
- `solidez-conversacion`: la conversación sigue funcionando tras cortes y mensajes simultáneos, y las consultas se apoyan en datos.

### Modified Capabilities
- `diccionario-acciones`: largo del parámetro de texto.

## Impact

`app/assistant/`, `app/api/chat/`, `app/main.py`, `behavior-agent/` (versión 14), pruebas. Cada consulta hace al menos una llamada a una tool: más latencia cuando antes respondía de memoria.
