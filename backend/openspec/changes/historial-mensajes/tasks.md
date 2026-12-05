## 1. Repositorio y servicio

- [x] 1.1 `api/conversations/repository.py`: guardar un mensaje y leer los últimos 100; `HistoryUnavailable` sin datos de conexión
- [x] 1.2 `api/conversations/service.py` y `schemas.py` (`role`, `parts` válidas, `id` texto), con traducción del rol
- [x] 1.3 Pruebas: repositorio contra la base real y servicio con un repositorio falso

## 2. Guardar desde el chat

- [x] 2.1 `ChatService`: protocolo `MessageStore`, guardar el mensaje del cliente, acumular las partes y guardar la respuesta al terminar bien
- [x] 2.2 Guardar falla abierta con log sin el texto ni la URL
- [x] 2.3 Pruebas: respuesta con partes, respuesta fallida, rechazado y base caída

## 3. Leer el historial

- [x] 3.1 Router real de `GET /conversations/1/messages`; 404 para otra conversación; vacío sin base
- [x] 3.2 Cableado en `main.py` y `chat/router.py`
- [x] 3.3 Pruebas del endpoint y una prueba de integración «hablar, recargar y volver»

## 4. Cierre

- [x] 4.1 `PATRON.md`, README, `solucion.md`, `pasos-app.md` y `temp/b24-*.md`
- [x] 4.2 Suite, `ruff`, `pyright` y verificación real con `curl`
