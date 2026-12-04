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
| `catalogo`     | Carga telas, colores y variantes (`negocio`) y las fichas (`rag`) desde los CSV. Agrega y actualiza | No         |
| `embeddings`   | Calcula los vectores de las fichas nuevas o cambiadas                                               | Sí         |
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
- Los vectores se calculan solo para las fichas nuevas o cuyo `hash` cambió en `documentos.csv`. 1000 telas son unos 4000 textos, centavos de OpenAI.
- **No borra:** si quitas una tela del CSV, sigue en la base. Para limpiar, `./dev.sh reset` en `infra/local` y vuelve a cargar.
- Las imágenes no se suben aquí; la base solo guarda sus rutas.

## Pruebas y calidad

```bash
uv run pytest                                  # usa la base de infra/local; si no responde, omite las de integración
uv run ruff check && uv run ruff format --check
uv run pyright
```
