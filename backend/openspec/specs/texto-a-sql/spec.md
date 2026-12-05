# texto-a-sql Specification

## Purpose

Responder preguntas sobre el catálogo con datos reales: el asistente recupera del diccionario lo relevante, genera SQL, lo valida y ejecuta de forma segura y entrega el resultado al modelo que redacta.

## Requirements

### Requirement: Consulta al catálogo como tool
Cuando está configurada, el camino de consulta SHALL ofrecer la tool `query_catalog`, que recibe la pregunta en lenguaje natural y devuelve columnas y filas del catálogo. El modelo que redacta SHALL no escribir el SQL.

#### Scenario: Telas rojas
- **WHEN** el cliente pregunta «¿Qué telas rojas tienen?»
- **THEN** el modelo llama a `query_catalog` y redacta con las filas obtenidas

### Requirement: Contexto desde el diccionario de datos
Para generar el SQL se SHALL recuperar, por similitud con la pregunta, las tablas relevantes (como máximo 2) con sus columnas, descripciones, sinónimos y valores de ejemplo, y los 3 ejemplos más parecidos, con la conexión del usuario `app`.

#### Scenario: Ejemplos parecidos
- **WHEN** se pregunta por telas para exterior
- **THEN** el modelo del SQL recibe la descripción de `negocio.v_catalogo`, sus columnas y 3 ejemplos ordenados por parecido

### Requirement: SQL seguro
Todo SQL generado SHALL pasar por el validador y ejecutarse con el ejecutor de solo lectura de `consulta-sql-segura`. Lo rechazado SHALL no ejecutarse.

#### Scenario: El modelo genera un borrado
- **WHEN** el modelo del SQL devuelve un `DELETE`
- **THEN** no se ejecuta y cuenta como un intento fallido

### Requirement: Máximo dos reintentos
Si el SQL es rechazado o falla al ejecutarse, se SHALL pedir otro indicando el SQL anterior y el error, con un máximo de 2 reintentos. Agotados, la tool SHALL responder que no pudo consultar, sin inventar datos.

#### Scenario: Columna inexistente y corrección
- **WHEN** el primer SQL usa una columna que no existe y el segundo es correcto
- **THEN** el segundo intento recibe el error y la tool devuelve las filas

#### Scenario: Tres fallos
- **WHEN** los tres intentos fallan
- **THEN** la tool informa que no pudo consultar y la respuesta llega al cliente sin error del flujo

### Requirement: Resultado acotado
La tool SHALL entregar al modelo como máximo 30 filas, indicando el total obtenido, y SHALL decir explícitamente cuando no hay ninguna.

#### Scenario: Muchas filas
- **WHEN** la consulta devuelve 80 filas
- **THEN** el modelo recibe 30 y se le indica que son 30 de 80

### Requirement: Aviso de consulta
Antes de consultar, el agente SHALL emitir como avance el texto que la política define para la consulta.

#### Scenario: Aviso en el flujo
- **WHEN** el modelo llama a `query_catalog` en `POST /chat`
- **THEN** el flujo trae un `data-status` «Consultando el catálogo…» antes de las filas redactadas

### Requirement: Configuración opcional y fallos de la base
La consulta SHALL estar disponible solo si `SQL_MODEL`, `EMBEDDING_MODEL`, `DATABASE_URL_APP`, `DATABASE_URL_SQL_LECTOR` y la clave de OpenAI están definidos y `FAKE_LLM` está apagado. Si falta algo, el agente SHALL funcionar sin la tool y el log SHALL nombrar lo que falta sin valores. Si la base no responde, la tool SHALL informar que el catálogo no está disponible.

#### Scenario: Sin conexión del diccionario
- **WHEN** `DATABASE_URL_APP` está vacío
- **THEN** el servidor arranca, el log nombra `DATABASE_URL_APP` y el modelo no recibe `query_catalog`

#### Scenario: Base apagada
- **WHEN** la base no responde durante una pregunta
- **THEN** la tool informa que el catálogo no está disponible y no se muestra ninguna contraseña

### Requirement: Prueba manual por línea de comandos
`python -m app.assistant.tools.catalog "<pregunta>"` SHALL mostrar el SQL de cada intento, su error si lo hubo y las filas finales.

#### Scenario: Pregunta respondida
- **WHEN** se ejecuta con una pregunta sobre el catálogo
- **THEN** imprime el SQL generado y las filas
