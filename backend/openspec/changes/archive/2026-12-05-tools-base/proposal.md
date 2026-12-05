# Proposal

## Why

Los cuatro caminos de B13 responden un texto fijo. Para darles contenido, el modelo tiene que poder **usar tools**: elegir una función, recibir su resultado y redactar con él. B14 construye esa base con una tool sencilla, antes de la de Text-to-SQL (B17), las de interfaz (B20) y el diccionario de acciones (B15).

## What Changes

- **Forma estándar de una tool:** función con un schema Pydantic para sus argumentos y un **registro** único; el modelo solo ve y ejecuta lo registrado.
- **Una tool de ejemplo:** convertir metros a yardas (1 yarda = 0,9144 m).
- **El camino de consulta deja de ser de relleno:** `data_query` llama a `ANSWER_MODEL` con las tools; si el modelo pide una, se ejecuta y su resultado vuelve al modelo, con un máximo de 3 rondas por mensaje.
- Los otros tres caminos siguen con texto fijo.
- Vuelve a usarse `system-prompt.md`; se actualiza para mencionar la conversión, y `classifier-prompt.md` para que una conversión de medidas sea `consulta`.
- **BREAKING (configuración):** el agente vuelve a requerir `ANSWER_MODEL` además de `ROUTER_MODEL`; `placeholder_replies` ya no admite `consulta`. `policy.yaml` pasa a `version: 3`.
- **Fuera de alcance:** consultar la base (B16, B17), tools de interfaz y acciones (B15, B20), memoria (B23), reintentos (B26) y mostrar al cliente qué tool se usó.

## Capabilities

### New Capabilities
- `herramientas-agente`: cómo se define y registra una tool, el ciclo en que el modelo la elige y se ejecuta, sus errores y su límite, y la tool de conversión de medidas.

### Modified Capabilities
- `agente-conversacional`: el camino de consulta redacta con el modelo y puede usar tools; cambian la configuración necesaria, el modelo falso y lo que muestra Studio.
- `comportamiento-agente`: las respuestas fijas son solo de tres intenciones.
- `clasificador-intencion`: convertir medidas de tela cuenta como consulta.

## Impact

- **Código:** nuevo `backend/app/assistant/tools/`; cambian `assistant/agent/` (grafo, armado, modelos, Studio), `assistant/behavior/models.py`, los tres archivos de `behavior-agent/`, `evals/intent-cases.yaml`, README, `PATRON.md` y `pasos-app.md`.
- **Pruebas:** nuevas de la tool y del ciclo con un modelo falso que pide tools; cambian las del grafo, el armado, los endpoints y el comportamiento.
- **Dependencias:** ninguna nueva (`ToolNode` viene con LangGraph).
- **Costo:** una consulta pasa de 1 llamada al modelo a 2 o 3 (clasificar, elegir la tool y redactar).
