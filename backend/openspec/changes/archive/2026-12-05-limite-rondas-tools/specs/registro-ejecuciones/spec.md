# Spec Delta

## MODIFIED Requirements

### Requirement: Una fila de ejecución por respuesta guardada
Con `DATABASE_URL_APP` configurado, cuando `POST /chat` guarda el mensaje del asistente SHALL guardar una fila en `chat.ejecuciones` enlazada a ese mensaje. La fila SHALL llevar la intención del camino que respondió (`consulta`, `recomendacion`, `contacto` o `fuera_de_tema`; un rechazo de la moderación cuenta como `fuera_de_tema`), las telas mostradas (ids sin repetir), si se entregó el botón de WhatsApp, `desde_cache` verdadero si alguna consulta de la petición (catálogo o búsqueda de fichas) salió de la caché y falso si no, los milisegundos hasta el primer texto y hasta el final, el modelo que redactó la respuesta y los tokens de entrada y salida sumados de todas las llamadas al modelo de esa petición.

#### Scenario: Consulta con tarjetas
- **WHEN** el cliente pregunta por telas y la respuesta muestra dos tarjetas
- **THEN** la fila tiene intención `consulta`, las dos ids en `telas_mostradas`, `derivo_whatsapp` falso y `ms_total` mayor o igual que `ms_primer_evento`

#### Scenario: Pregunta repetida
- **WHEN** el cliente repite una pregunta cuya consulta ya estaba en la caché
- **THEN** la fila tiene `desde_cache` verdadero

#### Scenario: Derivación a un asesor
- **WHEN** la respuesta entrega el botón de WhatsApp
- **THEN** la fila tiene intención `contacto` y `derivo_whatsapp` verdadero

#### Scenario: Mensaje rechazado por la moderación
- **WHEN** la moderación rechaza el mensaje
- **THEN** la fila tiene intención `fuera_de_tema`, sin SQL, sin telas y con los milisegundos medidos

#### Scenario: Respuesta fallida
- **WHEN** el agente falla después de clasificar el mensaje
- **THEN** la fila enlazada al mensaje del asistente lleva la intención y en `error` el tipo del error, sin su texto

#### Scenario: Falla antes de clasificar
- **WHEN** falla la clasificación
- **THEN** no hay fila, porque `intencion` es obligatoria; quedan el historial, el log y las métricas
