# Spec Delta

## Purpose
Ver cómo opera el sistema desplegado y evitar consumos olvidados.

## ADDED Requirements

### Requirement: Logs y panel
Los logs de la API y de las tareas SHALL llegar a CloudWatch con retención de 7 días. Un panel SHALL mostrar CPU y memoria de la tarea, errores del ALB, conexiones de RDS y las métricas propias del asistente.

#### Scenario: Tras un chat
- **WHEN** se responde un mensaje desplegado
- **THEN** su `request_id` aparece en los logs y sus métricas en el panel

### Requirement: Alerta de presupuesto
La pila base SHALL crear un presupuesto que avise por correo al consumir 10 USD. El correo SHALL llegar como parámetro.

#### Scenario: Sin correo
- **WHEN** no se indica correo
- **THEN** `up.sh` se detiene antes de crear la base

### Requirement: Comprobar el apagado
`check.sh` SHALL distinguir los recursos permanentes de los que cuestan por hora y avisar si queda alguno de estos.

#### Scenario: Tras apagar
- **WHEN** se ejecuta después de `down.sh`
- **THEN** no queda ALB, tarea ni instancia de RDS
