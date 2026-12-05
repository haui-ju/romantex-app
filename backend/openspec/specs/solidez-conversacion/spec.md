# solidez-conversacion Specification

## Purpose
Mantener usable la conversación pase lo que pase con una respuesta y evitar respuestas sobre el catálogo sin datos del momento.

## Requirements

### Requirement: Una respuesta a medias no rompe la conversación
El modelo SHALL NOT recibir pedidos de tool sin todos sus resultados ni resultados sin pedido. Un corte del cliente SHALL registrarse en el log.

#### Scenario: Mensaje tras un corte
- **WHEN** el cliente corta una respuesta a mitad de una tool y envía otro mensaje
- **THEN** el mensaje se responde con normalidad

### Requirement: Un turno a la vez
El servidor SHALL atender los mensajes de la conversación de uno en uno.

#### Scenario: Dos a la vez
- **WHEN** llegan dos mensajes simultáneos
- **THEN** ambos se responden, el segundo después del primero

### Requirement: La consulta se apoya en datos del turno
Con la consulta del catálogo disponible, la primera llamada de cada mensaje de consulta SHALL estar obligada a usar una tool de datos.

#### Scenario: Pregunta repetida
- **WHEN** el cliente repite una pregunta ya respondida
- **THEN** el modelo vuelve a usar una tool de datos antes de redactar

### Requirement: Preferencias duraderas y sin repetir
El extractor SHALL recibir las preferencias ya guardadas y SHALL guardar solo hechos o gustos duraderos que no estuvieran.

#### Scenario: Necesidad de ahora
- **WHEN** el cliente dice que quiere una tela para un sofá
- **THEN** eso no se guarda como preferencia
