# Proposal

## Why

El comando de carga (`app/carga/`) funciona y tiene pruebas, pero se escribió con nombres en español, un solo nivel de carpetas, dataclasses y dicts a mano, y sin linter ni verificador de tipos. Todo lo que viene después (contrato, agente, nodos) va a copiar su estilo y a importar `config`, `bd` y `vectores`. Si no se ordena ahora, cada change siguiente hereda el desorden; refactorizar después costaría más. El diccionario además vive en un solo YAML que mezcla la vista con los ejemplos y no deja descripciones dentro de la propia base.

## What Changes

- **Paquete renombrado y reorganizado por responsabilidad:** `app/carga/` pasa a `app/loader/` con subpaquetes (`database`, `catalog`, `embeddings`, `dictionary`, `checkpointer`, `verification`), un archivo por responsabilidad (modelos, lectura, repositorio, servicio) y todos los identificadores, archivos y pruebas en inglés. Los identificadores de la base (`negocio`, `v_catalogo`, `familia`…) siguen en español porque los fija `db.md`, y viven solo dentro de cadenas SQL. Los pasos del comando conservan sus nombres en español (`catalogo`, `embeddings`, `diccionario`, `checkpointer`, `verificar`, `todo`).
- **Pydantic v2:** la configuración pasa a `pydantic-settings` (mismas variables de entorno) y las definiciones del diccionario y sus ejemplos se validan como modelos Pydantic al leer el YAML, en lugar de dicts y dataclasses.
- **Diccionario con un YAML por tabla:** `diccionario/v_catalogo.yaml` y `ejemplos.yaml` pasan a `dictionary/tables/negocio.v_catalogo.yaml` (una definición por tabla o vista descrita) y `dictionary/examples.yaml`, con claves en inglés y el texto en español.
- **`COMMENT ON`:** el paso `diccionario` escribe la descripción de la vista y de cada columna como comentario en PostgreSQL, desde el mismo YAML, de modo que la base queda autodocumentada y `verificar` comprueba que los comentarios coinciden.
- **Calidad automática:** `ruff` (lint y formato) y `pyright` configurados en `pyproject.toml` y limpios sobre `app/` y `tests/`.
- **Documentación:** `README.md` del backend con el comando nuevo (`python -m app.loader`) y la estructura.
- **Sin cambio de comportamiento visible:** mismas tablas, mismos datos, mismos embeddings reutilizados, mismos códigos de salida y mensajes; las pruebas existentes siguen cubriendo lo mismo, con nombres en inglés.
- **Fuera de alcance:** describir otras tablas además de `negocio.v_catalogo`, CI (change `ci-backend`), `Dockerfile`, FastAPI y el contrato de las partes.

## Capabilities

### New Capabilities
- `calidad-codigo`: reglas verificables del código del backend: `ruff` y `pyright` sin errores, estructura por responsabilidad, nombres en inglés y modelos Pydantic en los bordes.

### Modified Capabilities
- `diccionario-datos`: el diccionario se define con un archivo por tabla y se refleja como `COMMENT ON` en la base, con verificación.

## Impact

- **Código:** `app/carga/` se reemplaza por `app/loader/`; `diccionario/` por `dictionary/`; `tests/` se reorganiza y renombra al inglés. `pyproject.toml` y `uv.lock` agregan `pydantic`, `pydantic-settings` (runtime) y `ruff`, `pyright` (dev).
- **Comando:** `python -m app.carga` pasa a `python -m app.loader`. Hay que actualizar `backend/README.md`; `infra/local/README.md` solo cita el README del backend. La tarea de inicialización de AWS (`up.sh`, change futuro de infra) debe usar el nombre nuevo.
- **Base de datos:** se agregan comentarios a `negocio.v_catalogo` y sus columnas; ninguna tabla ni dato cambia.
- **Dependencias externas:** ninguna nueva en tiempo de ejecución más allá de Pydantic; OpenAI solo se llama a mano (las pruebas usan el vectorizador falso).
