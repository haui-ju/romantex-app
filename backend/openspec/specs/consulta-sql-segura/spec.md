# consulta-sql-segura Specification

## Purpose

Ejecutar sin riesgo consultas SQL que no escribió una persona de confianza: solo lecturas sobre el catálogo, con filas y tiempo acotados, con validación en el código y permisos en la base.

## Requirements

### Requirement: Solo una consulta de lectura
El validador SHALL aceptar exactamente una sentencia que sea un `SELECT`, incluidas las uniones y las expresiones `WITH` de solo lectura. SHALL rechazar cualquier otra sentencia, varias sentencias juntas, toda escritura o cambio de estructura en cualquier nivel, `SELECT … INTO`, los bloqueos `FOR UPDATE` o `FOR SHARE` y el texto que no se pueda analizar.

#### Scenario: Borrado o modificación
- **WHEN** se valida un `DROP TABLE negocio.telas` o un `UPDATE negocio.variantes SET precio_metro = 1`
- **THEN** se rechaza con un motivo en español y no se ejecuta nada

#### Scenario: Segunda sentencia inyectada
- **WHEN** se valida `SELECT nombre FROM negocio.telas; DELETE FROM negocio.telas`
- **THEN** se rechaza la consulta entera

#### Scenario: Escritura escondida
- **WHEN** se valida una consulta `WITH` que borra filas y luego las lee
- **THEN** se rechaza

### Requirement: Solo el esquema del catálogo
Toda tabla o vista leída SHALL escribirse como `negocio.<nombre>`, salvo los nombres definidos por la propia consulta con `WITH`. SHALL rechazarse cualquier otro esquema, incluidos los del sistema, y las tablas sin esquema.

#### Scenario: Conversaciones
- **WHEN** se valida `SELECT * FROM chat.mensajes`, solo o dentro de una subconsulta
- **THEN** se rechaza

### Requirement: Solo funciones conocidas
SHALL rechazarse toda función que el validador no reconozca como una función estándar de consulta y toda función del sistema, como las que esperan, leen archivos, cambian la configuración o ejecutan otra consulta.

#### Scenario: Función peligrosa
- **WHEN** se valida `SELECT pg_sleep(60)` o `SELECT query_to_xml('select * from chat.mensajes', true, true, '')`
- **THEN** se rechaza y el motivo nombra la función

### Requirement: Límite de filas
La consulta validada SHALL tener un `LIMIT` de como máximo 200. Si no lo trae, o es mayor, o no es un número, el validador SHALL poner 200; si es menor, SHALL conservarlo.

#### Scenario: Sin límite
- **WHEN** se valida `SELECT nombre FROM negocio.telas`
- **THEN** la consulta que se ejecuta termina con `LIMIT 200`

#### Scenario: Límite pequeño
- **WHEN** la consulta pide `LIMIT 5`
- **THEN** se conserva 5

### Requirement: Ejecución con el usuario de solo lectura
El ejecutor SHALL aceptar solo consultas validadas y correrlas con la conexión de `DATABASE_URL_SQL_LECTOR`, en una sesión de solo lectura, devolviendo los nombres de las columnas y las filas.

#### Scenario: Consulta del catálogo
- **WHEN** se ejecuta una consulta validada sobre `negocio.v_catalogo`
- **THEN** devuelve las columnas pedidas y las filas

#### Scenario: Sin conexión configurada
- **WHEN** `DATABASE_URL_SQL_LECTOR` está vacío
- **THEN** la ejecución falla con un mensaje en español que nombra la variable, y el servidor sigue arrancando sin ella

### Requirement: La base es el segundo candado
Aunque una sentencia llegara a la base sin pasar por el validador, `sql_lector` SHALL no poder escribir en `negocio` ni leer otros esquemas, y una consulta que supere el tiempo máximo SHALL cortarse.

#### Scenario: Escritura directa
- **WHEN** se intenta un `DELETE` con la conexión de `sql_lector`
- **THEN** la base lo rechaza y los datos no cambian

### Requirement: Errores sin detalles internos
Un fallo al ejecutar (sintaxis, columna inexistente, permiso, tiempo o conexión) SHALL devolverse como un error propio con un mensaje en español que no incluya la cadena de conexión ni la contraseña.

#### Scenario: Columna inexistente
- **WHEN** se ejecuta una consulta con una columna que no existe
- **THEN** falla con el error propio, que dice qué columna falta y no muestra la contraseña

### Requirement: Prueba manual por línea de comandos
`python -m app.assistant.sql "<consulta>"` SHALL mostrar el SQL que se ejecutaría y sus filas, o el motivo del rechazo con código de salida distinto de cero.

#### Scenario: Consulta rechazada
- **WHEN** se ejecuta el comando con un `DROP`
- **THEN** imprime el motivo y termina con error
