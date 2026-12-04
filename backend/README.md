# Backend

Base de datos y API del asistente de ROMANTEX. Hoy cubre la base y su carga; la API llega con los siguientes changes. Requiere Python 3.12 y [uv](https://docs.astral.sh/uv/).

## Cargar la base

1. Levanta la base: en `../infra/local`, `./dev.sh up` y `./dev.sh init` (ver su README).
2. Prepara tu configuración, una sola vez:
   ```bash
   uv sync
   cp .env.example .env    # completa las claves (las de la base están en ../infra/local/.env)
   ```
3. Ejecuta:
   ```bash
   uv run python -m app.loader todo
   ```

`todo` se puede repetir sin miedo: solo hace lo que cambió.

## Pasos

Cada paso se ejecuta solo con `uv run python -m app.loader <paso>`.

| Paso           | Qué hace                                                                                            | Usa OpenAI |
| -------------- | --------------------------------------------------------------------------------------------------- | ---------- |
| `catalogo`     | Carga telas, colores y variantes (`negocio`) y el texto de las fichas (`rag`, sin vector) desde los CSV | No     |
| `reembed`      | Calcula el vector de los fragmentos que no lo tienen. `reembed --force` recalcula todos             | Sí         |
| `diccionario`  | Carga el diccionario, sus ejemplos y los `COMMENT ON` de la base                                    | Sí         |
| `checkpointer` | Crea las tablas de memoria de LangGraph                                                             | No         |
| `verificar`    | Comprueba conteos, vectores, permisos, comentarios y ejemplos                                       | No         |
| `todo`         | Los cinco, en ese orden                                                                             | Sí         |

## Agregar productos

Con las telas nuevas ya en los CSV de `../data/salida/csv/` (se generan con `../data`, ver su README):

```bash
uv run python -m app.loader todo
```

- Las telas nuevas se agregan y las existentes se actualizan.
- Los vectores se calculan solo para los fragmentos sin vector (los nuevos o los de texto cambiado). 1000 telas son unos 4000 textos, centavos de OpenAI.
- **No borra:** si quitas una tela del CSV, sigue en la base. Para limpiar, `./dev.sh reset` en `infra/local` y vuelve a cargar.
- Las imágenes no se suben aquí; la base solo guarda sus rutas.

## Fichas y vectores (`reembed`)

Cada ficha es un texto por tela y sección en `rag.fragmentos`. El vector se calcula aparte, con `reembed`:

- **Ficha nueva por SQL** (o texto corregido): el fragmento queda sin vector. Corre `uv run python -m app.loader reembed` y solo se calculan esos. Mientras no lo hagas, la tela existe en `negocio` pero no aparece en la búsqueda por significado.
- **Cambiaste de modelo** (`EMBEDDING_MODEL`): `uv run python -m app.loader reembed --force` recalcula todos. Un modelo con otra dimensión exige además cambiar `vector(1536)` en `db/`.
- **Un precio o un stock** no necesita nada: esos datos no tienen vector. Por eso las fichas no deben mencionarlos.
- `verificar` falla si quedan fragmentos sin vector y te dice que corras `reembed`.

> **Si ya tenías la base de antes de este change:** el esquema de `rag` cambió y aún no hay migraciones. Recrea la base con `./dev.sh reset` en `../infra/local` y vuelve a cargar con `todo`. Los CSV siguen siendo la fuente solo de forma transitoria: los reemplazan las semillas SQL.

## Pruebas y calidad

```bash
uv run pytest                                  # usa la base de infra/local; si no responde, omite las de integración
uv run ruff check && uv run ruff format --check
uv run pyright
```
