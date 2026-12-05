# Tasks

## 1. Store

- [x] 1.1 Crear las tablas del Store en el paso `checkpointer` y ajustar `search_path`. Verificación: dos ejecuciones sin error contra la base local; `./dev.sh` y `loader verificar` correctos.
- [x] 1.2 Servicio de preferencias en `assistant/memory/` y `Memory.open()` con Store. Verificación: pruebas con `InMemoryStore`: sin repetidos, tope de 10, fallo de lectura y de escritura.

## 2. Grafo

- [x] 2.1 Nodo `recall`, `learn` guardando en el Store y límite del grafo. Verificación: pruebas de dos hilos, una sola lectura por mensaje y caminos que no leen.

## 3. Cierre

- [x] 3.1 Actualizar `db.md` (columnas reales), `solucion.md`, `PATRON.md`, README y `pasos-app.md`; `pytest`, `ruff` y `pyright`.
- [x] 3.2 Reconstruir la imagen y probar con OpenAI real: preferencia en un hilo y recuperada en otro; revisar los logs y repetir los chats para ver si siguen los errores aplazados.
