# registro-ejecuciones Specification

## Purpose
Medir cada respuesta del asistente y guardarla en `chat.ejecuciones`, de donde salen los indicadores y el consumo de OpenAI del informe.

## Requirements

### Requirement: Una fila de ejecución por respuesta guardada
Con `DATABASE_URL_APP` configurado, cuando `POST /chat` guarda el mensaje del asistente SHALL guardar una fila en `chat.ejecuciones` enlazada a ese mensaje, con la intención del camino que respondió (`consulta`, `recomendacion`, `contacto` o `fuera_de_tema`; un rechazo de la moderación cuenta como `fuera_de_tema`).

#### Scenario: Mensaje rechazado por la moderación
- **WHEN** la moderación rechaza el mensaje
- **THEN** la fila tiene intención `fuera_de_tema`, sin SQL, sin telas y con los milisegundos medidos

### Requirement: Datos medidos en la fila
La fila SHALL llevar las telas mostradas (ids sin repetir), si se entregó el botón de WhatsApp, `desde_cache` verdadero solo si alguna consulta de la petición salió de la caché, los milisegundos hasta el primer texto y hasta el final, el modelo que redactó y los tokens de entrada y salida sumados de todas las llamadas.

#### Scenario: Consulta con tarjetas
- **WHEN** el cliente pregunta por telas y la respuesta muestra dos tarjetas
- **THEN** la fila tiene intención `consulta`, las dos ids en `telas_mostradas`, `derivo_whatsapp` falso y `ms_total` mayor o igual que `ms_primer_evento`

#### Scenario: Pregunta repetida
- **WHEN** el cliente repite una pregunta cuya consulta ya estaba en la caché
- **THEN** la fila tiene `desde_cache` verdadero

#### Scenario: Derivación a un asesor
- **WHEN** la respuesta entrega el botón de WhatsApp
- **THEN** la fila tiene intención `contacto` y `derivo_whatsapp` verdadero

### Requirement: Fila de una respuesta fallida
Si la respuesta falla después de clasificar, la fila SHALL llevar en `error` el tipo del error, sin su texto. Si falla antes de clasificar SHALL NOT guardarse fila.

#### Scenario: Respuesta fallida
- **WHEN** el agente falla después de clasificar el mensaje
- **THEN** la fila enlazada al mensaje del asistente lleva la intención y en `error` el tipo del error, sin su texto

#### Scenario: Falla antes de clasificar
- **WHEN** falla la clasificación
- **THEN** no hay fila, porque `intencion` es obligatoria; quedan el historial, el log y las métricas

### Requirement: SQL generado y reintentos
Si la petición consultó el catálogo, la fila SHALL guardar el último SQL que se generó, `sql_ok` verdadero si ese SQL devolvió un resultado y falso si se agotaron los intentos, y `reintentos` igual a los intentos adicionales al primero (0 a 2). Si no hubo consulta, `sql_generado` y `sql_ok` SHALL quedar en NULL y `reintentos` en 0. Cuando hubo varias consultas en la petición se guarda la última.

#### Scenario: SQL corregido en el segundo intento
- **WHEN** el primer SQL falla al ejecutarse y el segundo funciona
- **THEN** la fila guarda el segundo SQL, `sql_ok` verdadero y `reintentos` 1

#### Scenario: Se agotan los intentos
- **WHEN** los tres intentos fallan
- **THEN** la fila guarda el tercer SQL, `sql_ok` falso y `reintentos` 2

### Requirement: Costo calculado con precios configurados
`costo_usd` SHALL calcularse con el precio por millón de tokens de entrada y de salida de cada modelo, tomado de `policy.yaml`, sumando todas las llamadas al modelo de la petición. Si alguna llamada usó un modelo sin precio configurado, `costo_usd` SHALL quedar en NULL en vez de un valor parcial.

#### Scenario: Modelo con precio
- **WHEN** una petición gasta 1 000 tokens de entrada y 500 de salida con un modelo de 2 y 8 dólares por millón
- **THEN** `costo_usd` es 0.006000

#### Scenario: Modelo sin precio
- **WHEN** el modelo usado no está en la tabla de precios
- **THEN** `costo_usd` es NULL y los tokens sí se guardan

### Requirement: Medir no rompe el chat
Si guardar la ejecución falla, `POST /chat` SHALL terminar la respuesta con normalidad y SHALL registrar el fallo sin el texto del cliente ni los datos de conexión. Sin base (o con `FAKE_LLM`) no se guarda nada y el chat funciona igual.

#### Scenario: Base caída al guardar la ejecución
- **WHEN** la base no responde al guardar la fila
- **THEN** el flujo ya terminó con `finish` y el log registra el tipo de error sin la contraseña
