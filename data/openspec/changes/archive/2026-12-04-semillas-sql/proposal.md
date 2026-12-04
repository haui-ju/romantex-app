# Proposal

## Why

`data/` entrega el catálogo como CSV y el loader del backend los lee. Con el modelo de «base viva» acordado en `base-viva-documentos`, los datos iniciales son una **semilla**: SQL normal que se ejecuta una vez sobre una base vacía, que nunca pisa lo que el negocio edite después (un precio, un stock) y que no obliga a que exista un archivo intermedio. Este change cambia la salida del generador de CSV a SQL; el backend la consume en el change siguiente.

## What Changes

- **BREAKING (salida):** `python -m catalogo generar` escribe `salida/sql/01-negocio.sql` (las 8 tablas de `negocio`, en el orden de las llaves foráneas) y `salida/sql/02-rag.sql` (`rag.fragmentos`), en lugar de los CSV. Cada tabla se inserta con un `INSERT … ON CONFLICT DO NOTHING`: repetir la semilla no modifica nada de lo ya cargado.
- Los fragmentos entran solo con `tela_id`, `seccion` y `contenido`; `id` lo genera la base y `embedding` queda vacío hasta `reembed`.
- Desaparecen `documentos`, el `hash` y el `titulo` de la ficha (`rag.documentos` ya no existe), y con ellos `fichas.hash_ficha` y `fichas.titulo`.
- `imagenes` deja de leer y reescribir `variantes.csv`: reconstruye las tablas con la semilla del manifiesto, aplica los créditos de las fotos y reescribe el SQL.
- `manifiesto.json` toma conteos, créditos y hashes de las tablas y de los archivos SQL.
- `validar` reconstruye las tablas, comprueba que los SQL existan y sean idénticos a lo que las definiciones generarían, y valida la integridad referencial.
- La documentación y las specs `catalogo-telas`, `fichas-tecnicas` e `imagenes-catalogo` dejan de hablar de CSV.

**Fuera de alcance:** ejecutar la semilla (paso del backend, `semilla-mantenimiento`), quitar los CSV de `salida/csv/` (los lee el loader hasta ese change), renombrar al inglés el paquete `catalogo` y los identificadores de negocio sin `identity` (decisión pendiente del change 4, ver `design.md`).

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `catalogo-telas`: la salida es una semilla SQL por esquema, que no pisa lo editado, en lugar de un CSV por tabla; manifiesto y validación se ajustan.
- `fichas-tecnicas`: la ficha sale como filas de `rag.fragmentos` (sin documento, título ni hash).
- `imagenes-catalogo`: el crédito de cada variante vive en la semilla y no en `variantes.csv`.

## Impact

- Código: `data/catalogo/` (`generar.py`, archivo nuevo para escribir el SQL, `fichas.py`, `imagenes.py`, `manifiesto.py`, `validar.py`, `comandos.py`, `__main__.py`), `data/tests/`, `data/README.md` y las tres specs.
- `data/salida/sql/` es nuevo y se versiona con el resto de `salida/`. **`salida/csv/` queda como está y se vuelve obsoleto**: no se vuelve a generar y no refleja cambios en las definiciones. El loader del backend y sus pruebas lo siguen leyendo hasta que `semilla-mantenimiento` lo quite.
- No se toca `backend/` ni `infra/`. Se actualiza la fila B5 de `pasos-app.md` con lo pendiente del change 4.
