# Proposal

## Why

Una consulta al catálogo tarda unos 13 s (medido en B25: 10,5 s hasta el primer texto, casi todo embedding + generación de SQL con 13 000 tokens de entrada + base) y se repite igual cada vez que alguien pregunta lo mismo. Además, si OpenAI falla un instante (límite de uso, corte de red, error 5xx) hoy el cliente ve el error sin que se intente de nuevo, y se queda sin salida. solucion.md (§ escalabilidad y tolerancia a fallos) ya promete las dos cosas: caché de 1 hora y reintentos con WhatsApp como salida.

## What Changes

- Una caja nueva `assistant/cache/` con una caché en memoria con expiración (1 h por defecto) y tope de entradas, y una clave normalizada (sin mayúsculas, tildes ni espacios de más).
- La consulta del catálogo (pregunta completa → SQL → filas) y la búsqueda de fichas (necesidad + filtros → telas) guardan sus resultados correctos en esa caché. Los fallos y los resultados vacíos por intentos agotados no se guardan.
- Se guarda lo que devuelven las consultas, **no la respuesta completa**: el agente recuerda la conversación y el mismo texto puede significar cosas distintas («¿y en azul?»), así que nunca se sirve una respuesta armada para otro contexto. El modelo sigue redactando; se salta el embedding, el SQL y la base.
- `chat.ejecuciones.desde_cache` pasa a `true` cuando alguna consulta de la petición salió de la caché.
- `cache.ttl_seconds` y `cache.max_entries` van en `behavior-agent/policy.yaml` (versión 13).
- Todas las llamadas a OpenAI reintentan con espera creciente ante errores pasajeros (límite de uso, 5xx, corte de red, tiempo agotado): `OPENAI_MAX_RETRIES` (2) y `OPENAI_TIMEOUT_SECONDS` (30) en `.env`. Los reintentos quedan en el log. La moderación no reintenta: ya deja pasar el mensaje si falla.
- Si la respuesta falla después de los reintentos, el cliente recibe además el botón de WhatsApp (armado con su propio mensaje, sin llamar a ningún modelo) para no quedarse sin salida.

## Capabilities

### New Capabilities
- `cache-consultas`: caché de 1 h de los resultados de la consulta del catálogo y de la búsqueda de fichas.
- `reintentos-openai`: reintentos con espera creciente en las llamadas a OpenAI y el botón de WhatsApp cuando la respuesta falla igual.

### Modified Capabilities
- `registro-ejecuciones`: `desde_cache` deja de ser siempre `false`.

## Impact

- Código: nuevo `app/assistant/cache/`; `app/assistant/catalog/service.py` y `factory.py`; `app/assistant/search/service.py` y `factory.py`; `app/assistant/llm.py` (opciones compartidas de OpenAI); `app/assistant/moderation/factory.py`; `app/assistant/telemetry/recorder.py` (aciertos de caché); `app/api/executions/builder.py`; `app/api/chat/service.py` y `router.py`; `app/assistant/contact/service.py` (enlace sin modelo); `app/common/settings.py`, `logging.py`.
- Configuración: `OPENAI_MAX_RETRIES` y `OPENAI_TIMEOUT_SECONDS` en `.env` y `.env.example`; `cache` en `policy.yaml`.
- Sin dependencias nuevas (el cliente de OpenAI ya trae los reintentos) y sin cambios en el contrato de eventos ni en la base.
