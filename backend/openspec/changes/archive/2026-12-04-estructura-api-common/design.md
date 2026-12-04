## Context

Después de B9, `app/` tiene nueve carpetas y archivos sueltos al mismo nivel: tres temas HTTP, `core/`, `docs.py`, `agent/`, `behavior/` y `loader/`. B10 agrega `contract/` y B11 en adelante `classifier/` y `tools/`. `PATRON.md` ya define carpetas por tema; falta separar *qué es endpoint*, *qué es compartido* y *qué es el asistente*.

## Goals / Non-Goals

**Goals**
- Que se lea de un vistazo qué se expone por HTTP (`api/`), qué es transversal (`common/`) y dónde vive el asistente (`assistant/`).
- Que B10 en adelante nazca en la estructura nueva.

**Non-Goals**
- Cambiar rutas HTTP, respuestas, logs o configuración; mover `loader/`; editar aserciones de pruebas.

## Decisions

**1. Nombre `api/` y no `src/`.** En Python `src/` envuelve al paquete (`src/app/…`); dentro de `app/` confundiría. `api/` dice lo que contiene.

**2. `common/` solo para lo transversal.** Settings, logging, errores, trazas y `docs.py`. No es un cajón: los módulos con lógica propia (agente, comportamiento) no entran.

**3. `assistant/` agrupa agente y comportamiento.** Son el cerebro del asistente y los módulos futuros (clasificador, tools) pertenecen ahí. Alternativa descartada: dejarlos sueltos en `app/`, que repite el problema de la lista plana.

**4. `loader/` no se mueve.** Es un programa aparte (`python -m app.loader`); la ruta aparece en README, CI y pruebas. Alternativa descartada: `helpers/loader/`, que lo describe mal y cambia el comando.

**5. Imports.** Dentro de un mismo tema se mantienen los relativos de un punto. Entre zonas se usan relativos con los niveles necesarios (`from ...common.settings import …`), igual que hoy; `studio.py` conserva imports absolutos (`app.assistant.agent…`) porque LangGraph Studio lo carga por ruta.

**6. `BACKEND_DIR` no cambia.** `common/settings.py` queda a la misma profundidad que `core/settings.py` (`parents[2]`), así que `.env` y `behavior-agent/` se siguen encontrando. Una prueba existente de `DEFAULT_BEHAVIOR_DIR` lo cubre.

**7. Nombres de loggers sin cambio.** Los loggers usan cadenas (`"app.chat"`, `"app.agent"`) y siguen colgando de `app`; renombrarlos cambiaría los logs y no aporta.

**8. Pruebas.** Las carpetas de `tests/` imitan a `app/`: `tests/api/chat/` (service y sse), `tests/common/` (settings y tracing), `tests/assistant/agent/` y `tests/assistant/behavior/`. `tests/api/conftest.py`, `test_endpoints.py` y `test_cors_and_docs.py` se quedan donde están. Cada carpeta con su `__init__.py`.

**9. Se mueve con `git mv`** para conservar el historial (el usuario decide cuándo commitear).

## Risks / Trade-offs

- **Un import roto se ve tarde** → `ruff`, `pyright` y la suite completa lo atrapan; no se edita ninguna aserción.
- **`langgraph.json` apunta a una ruta vieja** → se actualiza y se comprueba cargando el grafo con `langgraph dev`.
- **Monkeypatch por cadena** (por ejemplo `"app.main.load_behavior"`) → se revisan las cadenas `"app.…"` en `tests/` y se corrigen las que apunten a módulos movidos.
- **Docs que mencionan rutas** (README, `PATRON.md`, `pasos-app.md`) → se actualizan en el mismo change.

## Migration Plan

1. Crear `api/`, `common/`, `assistant/` y mover con `git mv`.
2. Corregir imports en `app/` y `tests/`, y `langgraph.json`.
3. Alinear las carpetas de `tests/`.
4. Verificación completa (ruff, format, pyright, pytest con `REQUIRE_DATABASE=1`) y prueba a mano del servidor y de Studio.
5. `PATRON.md`, README y `pasos-app.md`.

Reversión: `git mv` a la inversa; no hay datos ni esquema.

## Open Questions

Ninguna.
