# Proposal

## Why

El agente solo responde texto. `solucion.md` §6 prevé botones que el modelo elige con una tool de interfaz y que la API verifica antes de enviarlos. Si el modelo escribiera los botones libremente podría inventar acciones que el sistema no atiende; por eso necesita un diccionario cerrado de acciones permitidas.

## What Changes

- **`behavior-agent/actions.yaml`:** diccionario de acciones, cada una con id, texto del botón, mensaje que envía y sus parámetros. Se valida al arrancar.
- **Dos acciones iniciales:** `recommend_fabric` («Recomiéndame una tela», sin parámetros) y `convert_to_yards` («Convertir {meters} m a yardas», con un parámetro numérico).
- **Tool `show_actions`:** el modelo pide botones por id y parámetros. La API arma el texto desde el diccionario; un id desconocido o con parámetros inválidos **se descarta**.
- **El flujo emite `data-actions`** después del texto, con la forma ya definida en el contrato (B10).
- `system-prompt.md` indica cuándo ofrecer botones; `policy.yaml` pasa a `version: 4`.
- **Fuera de alcance:** botones con URL y WhatsApp (B21), ver detalle y comparar, tarjetas y tablas (B20), botones en los caminos de respuesta fija y guardar las partes en el historial (B24).

## Capabilities

### New Capabilities
- `diccionario-acciones`: las acciones permitidas, cómo las pide el modelo, cómo se validan y cómo llegan al cliente.

### Modified Capabilities
- `comportamiento-agente`: el comportamiento incluye `actions.yaml`, validado al arrancar.
- `servidor-api`: el flujo de `POST /chat` puede incluir `data-actions`.

## Impact

- **Código:** `assistant/behavior/` (modelos y lector), `assistant/tools/` (nueva tool y registro construido con el diccionario), `assistant/agent/graph.py`, `api/chat/service.py`, `behavior-agent/`, README, `PATRON.md` y `pasos-app.md`.
- **Pruebas:** del lector, de la tool, del ciclo y del flujo.
- **Contrato, dependencias y base de datos:** sin cambios.
- **Costo:** ofrecer botones suma una llamada al modelo que redacta.
