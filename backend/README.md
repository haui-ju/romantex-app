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

`todo` se puede repetir sin miedo: la semilla solo corre sobre una base vacía y nunca vuelve a escribir sobre lo que cambies.

## Pasos

Cada paso se ejecuta solo con `uv run python -m app.loader <paso>`.

| Paso           | Qué hace                                                                                              | Usa OpenAI |
| -------------- | ----------------------------------------------------------------------------------------------------- | ---------- |
| `semilla`      | Ejecuta la semilla SQL de `../data/salida/sql` (catálogo y texto de las fichas, sin vector), **solo si no hay telas** | No |
| `reembed`      | Calcula el vector de los fragmentos que no lo tienen. `reembed --force` recalcula todos               | Sí         |
| `diccionario`  | Carga el diccionario, sus ejemplos y los `COMMENT ON` de la base                                      | Sí         |
| `checkpointer` | Crea las tablas de memoria de LangGraph                                                               | No         |
| `verificar`    | Comprueba invariantes del catálogo, vectores, permisos, comentarios y ejemplos                        | No         |
| `todo`         | Los cinco, en ese orden                                                                               | Sí         |

## La base es la fuente de verdad

La semilla es solo el punto de partida. Después, el catálogo se edita directo en la base:

- **Cambiar un precio o un stock:** un `UPDATE` sobre `negocio.variantes`. Se ve en la siguiente consulta; no hay nada que recalcular.
- **Agregar una tela:** `INSERT` en `telas` **sin `id`** (lo asigna la base), luego sus `tela_fibras` (deben sumar 100), `tela_usos`, `variantes` y las cuatro secciones de su ficha en `rag.fragmentos` (`descripcion`, `usos`, `especificaciones`, `cuidado`). Después:
  ```bash
  uv run python -m app.loader reembed     # calcula solo el vector de las fichas nuevas (centavos)
  uv run python -m app.loader verificar   # comprueba que la tela quedó completa
  ```
- **Corregir el texto de una ficha:** un `UPDATE` de `contenido`; el vector queda vacío y `reembed` lo recalcula. Mientras tanto la tela no aparece en la búsqueda por significado.
- **Cambiar de modelo** (`EMBEDDING_MODEL`): `reembed --force` recalcula todos. Un modelo con otra dimensión exige además cambiar `vector(1536)` en `db/`.
- Las fichas no deben mencionar precio ni stock: esos datos no se vectorizan.
- Las imágenes no se suben aquí. La base guarda su ruta; la semilla le antepone `CDN_BASE_URL`. Si cambias de CDN después, es un `UPDATE` de `imagen_miniatura_url` e `imagen_url`.

## Empezar de cero

La semilla no corre si ya hay telas, y repetirla repondría lo que borraste. Para recrear todo (también cuando el esquema cambia, porque aún no hay migraciones): `./dev.sh reset` en `../infra/local` y luego `todo`. Se vuelven a pagar los vectores de las fichas.

## Pruebas y calidad

```bash
uv run pytest                                  # usa la base de infra/local; si no responde, omite las de integración
uv run ruff check && uv run ruff format --check
uv run pyright
```
