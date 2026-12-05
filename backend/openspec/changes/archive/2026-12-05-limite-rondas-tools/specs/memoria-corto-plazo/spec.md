# Spec Delta

## MODIFIED Requirements

### Requirement: Al modelo solo se le envían los últimos mensajes
El estado SHALL conservar todos los mensajes. El modelo SHALL recibir siempre entero el turno en curso (desde el último mensaje del cliente) y, de lo anterior, solo lo que quepa hasta `limits.history_messages`, empezando en un mensaje del cliente, sin dejar un resultado de tool sin su petición.

#### Scenario: Historial largo
- **WHEN** el estado tiene más mensajes que el máximo
- **THEN** el modelo recibe el prompt del sistema y a lo sumo ese número de mensajes, el primero del cliente

#### Scenario: Turno más largo que el máximo
- **WHEN** el turno en curso tiene más mensajes que el máximo
- **THEN** el modelo recibe el turno completo, con el mensaje del cliente, y nada anterior
