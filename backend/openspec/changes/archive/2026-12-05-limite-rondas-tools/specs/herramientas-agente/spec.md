# Spec Delta

## MODIFIED Requirements

### Requirement: Límite de rondas
Cada mensaje SHALL admitir como máximo 3 rondas con tools de datos y 6 rondas en total. Cada tool de presentación (botones, tarjetas, tabla) SHALL poder mostrar algo una vez y SHALL NOT gastar rondas de datos. Al modelo SHALL ofrecérsele solo lo que aún puede usar; sin nada disponible SHALL tener que redactar.

#### Scenario: Dos consultas y presentación
- **WHEN** el modelo consulta dos veces, pide botones y luego tarjetas
- **THEN** redacta la respuesta y la ejecución termina sin error

#### Scenario: Cupo de datos agotado
- **WHEN** ya hubo 3 rondas con tools de datos
- **THEN** al modelo solo se le ofrecen las tools de presentación que no ha usado

#### Scenario: Presentación usada
- **WHEN** las tarjetas ya se mostraron
- **THEN** la tool de tarjetas no se vuelve a ofrecer en ese mensaje

#### Scenario: Modelo que no deja de pedir tools
- **WHEN** el modelo agota las 6 rondas
- **THEN** la siguiente llamada no le permite pedir tools y tiene que redactar

#### Scenario: Presentación que no mostró nada
- **WHEN** las tarjetas se pidieron con skus que no existen
- **THEN** la tool de tarjetas se vuelve a ofrecer, dentro del total de rondas

#### Scenario: Mensaje nuevo
- **WHEN** llega otro mensaje del cliente
- **THEN** los cupos empiezan de cero
