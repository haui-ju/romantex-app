# Spec Delta

## Purpose
Conservar los datos, vectores e historial entre apagados, sin volver a pagar la carga.

## ADDED Requirements

### Requirement: Respaldo en dos lugares
`backup.sh` SHALL respaldar la base desde una tarea dentro de la VPC, subir `latest.dump` y una copia con fecha a S3 y descargar una copia a `backups/`. En S3 SHALL conservarse las 5 últimas con fecha.

#### Scenario: Respaldo correcto
- **WHEN** termina `backup.sh`
- **THEN** los dos objetos existen en S3 y hay una copia local

### Requirement: Apagar solo con respaldo
`down.sh` SHALL eliminar las pilas temporales solo si el respaldo terminó bien y el archivo existe en S3 y no está vacío.

#### Scenario: Respaldo fallido
- **WHEN** la tarea de respaldo falla
- **THEN** no se elimina nada

### Requirement: Restauración fiel
La restauración SHALL recuperar datos, permisos, vectores, historial y memoria.

#### Scenario: Apagar y encender
- **WHEN** se ejecuta `down.sh` y luego `up.sh`
- **THEN** el historial previo se lee y `verificar` pasa sin recalcular vectores
