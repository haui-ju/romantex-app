# Tasks

> Rutas relativas a `project/app/backend/`. Python 3.12, Pydantic v2 y pytest. Sin red ni base de datos.

## 1. Base del módulo

- [ ] 1.1 Crear el esqueleto del paquete del contrato (`app/contrato/__init__.py`), `pyproject.toml` con Pydantic v2 y pytest fijados, y `tests/`. Verificar: `python -m pytest` corre sin pruebas fallidas.

## 2. Modelos de las partes

- [ ] 2.1 Modelos de `data-status` (siempre `transient: true`) y `data-product_cards` (1 a 8 `items`, campos obligatorios, URLs HTTPS, `moneda` = `PEN`). Archivos: `app/contrato/partes.py`, `tests/test_partes.py`. Verificar: pruebas de caso válido, elemento sin `imagen_miniatura_url`, URL `http://` y más de 8 elementos.
- [ ] 2.2 Modelos de `data-comparison_table` (primera columna `nombre`, 2 a 4 filas, un valor por columna) y `data-actions` (1 a 4 botones, exactamente uno de `prompt` o `url`). Archivos: `app/contrato/partes.py`, `tests/test_partes.py`. Verificar: pruebas de una sola fila, fila sin un valor y botón con `prompt` y `url` a la vez.
- [ ] 2.3 Modelo de `data-contact` (`motivo` en la lista cerrada, `mensaje` ≤ 500, `url` de `wa.me` cuyo `text` es el `mensaje` codificado) y función que arma la URL desde el número de la configuración. Archivos: `app/contrato/partes.py`, `tests/test_partes.py`. Verificar: prueba de que decodificar `text` devuelve el `mensaje`.

## 3. Eventos y codificador SSE

- [ ] 3.1 Modelos de los eventos del protocolo (`start` con `messageId`, `start-step`, `finish-step`, `text-start`, `text-delta`, `text-end`, partes de datos, `error` con `errorText`, `finish`). Archivos: `app/contrato/eventos.py`, `tests/test_eventos.py`. Verificar: cada modelo serializa al JSON del protocolo v7 documentado en `design.md`.
- [ ] 3.2 Codificador SSE con estado: `data: <json>\n\n`, cierre `data: [DONE]`, y rechazo de secuencias inválidas (texto sin `text-start`, `id` de texto distinto, `finish` repetido, eventos tras `[DONE]`, partes de datos con `id` repetido salvo reemplazo explícito). Archivos: `app/contrato/sse.py`, `tests/test_sse.py`. Verificar: pruebas de una secuencia válida completa y de cada secuencia inválida.
- [ ] 3.3 Cabeceras de la respuesta (`Content-Type: text/event-stream`, `x-vercel-ai-ui-message-stream: v1`, `Cache-Control: no-cache`) como constante del módulo. Archivos: `app/contrato/sse.py`, `tests/test_sse.py`. Verificar: prueba que compara las cabeceras.

## 4. Petición, ids e historial

- [ ] 4.1 Modelo de la petición de `POST /chat`: `message` único de rol `user` con una parte de texto de 1 a 2000 caracteres, campos extra ignorados y rechazo de `messages`. Archivos: `app/contrato/peticion.py`, `tests/test_peticion.py`. Verificar: pruebas de cuerpo válido, texto vacío, texto de 2001 caracteres y cuerpo con `messages`.
- [ ] 4.2 Validación de ids: función que recibe una parte de tarjetas o tabla y el conjunto de ids recuperados, devuelve la parte o `None` y registra los ids desconocidos. Archivos: `app/contrato/integridad.py`, `tests/test_integridad.py`. Verificar: prueba con ids 4 y 99 donde solo se recuperó el 4 (descarta y registra el 99).
- [ ] 4.3 Conversión eventos → partes guardadas: une los `text-delta` por `id`, descarta `data-status`, eventos de control y `error`, y conserva el orden. Traducción de rol `usuario`/`asistente` ↔ `user`/`assistant`, y armado del historial `[{id, role, parts, createdAt}]`. Archivos: `app/contrato/historial.py`, `tests/test_historial.py`. Verificar: pruebas de respuesta con texto y tarjetas, respuesta interrumpida por `error` y rol desconocido.

## 5. Esquemas, ejemplos y CORS

- [ ] 5.1 Script que exporta un JSON Schema por parte y por la petición a `contrato/esquemas/*.schema.json`, más `contrato/README.md` con la tabla de partes, claves y ejemplos. Archivos: `scripts/exportar_esquemas.py`, `contrato/`. Verificar: una prueba vuelve a exportar y comprueba que los archivos no cambiaron.
- [ ] 5.2 Ejemplos de stream del proyecto en `contrato/ejemplos/`: consulta («¿Qué telas rojas tienen?», con tarjetas y botones), recomendación (sofá y gatos), comparación (tabla), contacto (cotización por 200 metros), solo texto y error de OpenAI. Cada `.sse` va con su `.partes.json` esperado. Verificar: una prueba recorre cada ejemplo, valida todos los eventos con los modelos y comprueba que la conversión da exactamente su `.partes.json`.
- [ ] 5.3 Configuración de CORS: lectura de `CORS_ORIGENES` (lista sin comodín) y función que decide si un origen está permitido. Archivos: `app/contrato/cors.py`, `tests/test_cors.py`. Verificar: pruebas de origen de CloudFront permitido, `localhost:3000` en local y origen ajeno rechazado.

## 6. Verificación

- [ ] 6.1 Correr toda la batería y revisar que ningún ejemplo ni mensaje de error contenga trazas, SQL ni credenciales. Verificar: `python -m pytest` en verde y `grep -ri "traceback\|select \|password" contrato/ejemplos` sin resultados.

## Workflow follow-up

- Avisar al change `chat-streaming` (frontend) que lea `data-status` con `onData` y valide con `contrato/esquemas/`.
- Actualizar el ejemplo de `solucion.md` §6 con las claves en español (lo hace el usuario o el repositorio del informe).
- Archivar con `/opsx:archive contrato-partes` desde `project/app/backend`.
