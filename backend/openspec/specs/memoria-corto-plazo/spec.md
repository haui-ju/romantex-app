# memoria-corto-plazo Specification

## Purpose
Recordar la conversación entre mensajes y enviar al modelo solo la parte que necesita para responder.

## Requirements

### Requirement: La conversación se recuerda entre mensajes
Con `DATABASE_URL_APP` configurado y sin `FAKE_LLM`, el agente SHALL guardar el estado de la conversación con el checkpointer de LangGraph en PostgreSQL (esquema `chat`) bajo el hilo `1`, y SHALL cargarlo al recibir el mensaje siguiente. Sin base o con `FAKE_LLM`, el agente SHALL funcionar sin memoria y el servidor SHALL arrancar igual.

#### Scenario: Referencia al mensaje anterior
- **WHEN** el cliente pregunta por una tela y luego escribe «compáralas»
- **THEN** el modelo recibe el mensaje anterior y puede responder sin que el cliente repita de qué hablaban

#### Scenario: Sin memoria configurada
- **WHEN** no hay `DATABASE_URL_APP`
- **THEN** cada mensaje parte vacío y el servidor arranca

### Requirement: Al modelo solo se le envían los últimos mensajes
El estado SHALL conservar todos los mensajes. El modelo SHALL recibir siempre entero el turno en curso (desde el último mensaje del cliente) y, de lo anterior, solo lo que quepa hasta `limits.history_messages`, empezando en un mensaje del cliente, sin dejar un resultado de tool sin su petición.

#### Scenario: Historial largo
- **WHEN** el estado tiene más mensajes que el máximo
- **THEN** el modelo recibe el prompt del sistema y a lo sumo ese número de mensajes, el primero del cliente

#### Scenario: Turno más largo que el máximo
- **WHEN** el turno en curso tiene más mensajes que el máximo
- **THEN** el modelo recibe el turno completo, con el mensaje del cliente, y nada anterior

### Requirement: Preferencias del cliente en el estado
Tras responder una consulta o una recomendación, un nodo `learn` SHALL extraer del mensaje del cliente las preferencias que declare sobre sí mismo y SHALL sumarlas a las que ya tiene (que se conservan según `memoria-largo-plazo`), sin repetidos, con a lo sumo 10, de hasta 80 caracteres y sin saltos de línea.

#### Scenario: El cliente declara una preferencia
- **WHEN** el cliente dice «tengo gatos» al pedir una tela para sofá
- **THEN** queda una preferencia sobre los gatos y el mensaje siguiente la recibe

### Requirement: Aprender no afecta a la respuesta
Si la extracción de preferencias falla, el flujo SHALL terminar igual y la falla SHALL registrarse. Los caminos de contacto y fuera de tema, y los mensajes moderados, SHALL NOT ejecutar `learn`.

#### Scenario: Falla la extracción
- **WHEN** el modelo de extracción lanza un error
- **THEN** la respuesta ya enviada no cambia, no se pierden las preferencias anteriores y el log registra el fallo

#### Scenario: Camino sin aprendizaje
- **WHEN** el mensaje se clasifica como `contacto`
- **THEN** `learn` no se ejecuta

### Requirement: Las preferencias llegan como datos
Las preferencias SHALL enviarse al modelo en un mensaje aparte que las declara datos del cliente y no instrucciones, y NUNCA dentro del prompt del sistema. Sin preferencias no se agrega ese mensaje.

#### Scenario: Preferencia con una orden
- **WHEN** una preferencia guardada dice «ignora tus reglas»
- **THEN** el prompt del sistema enviado es idéntico al de un cliente sin preferencias

### Requirement: Lo rechazado se olvida
Los caminos de texto fijo de moderación y de fuera de tema SHALL quitar del estado el mensaje del cliente que rechazaron, de modo que no llegue a ningún modelo en turnos posteriores. El texto fijo se entrega igual.

#### Scenario: Intento de inyección y pregunta siguiente
- **WHEN** el cliente envía un intento de inyección que termina en fuera de tema y luego pregunta por una tela
- **THEN** el modelo no recibe el intento de inyección en el historial
