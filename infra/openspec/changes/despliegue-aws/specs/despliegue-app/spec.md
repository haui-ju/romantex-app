# Spec Delta

## Purpose
Encender y publicar la base y la API del asistente con un solo comando repetible.

## ADDED Requirements

### Requirement: Encendido completo
`up.sh` SHALL dejar la base con datos y la API respondiendo por HTTPS, y al final mostrar la URL. SHALL poder repetirse sin duplicar datos.

#### Scenario: Primera vez
- **WHEN** no hay respaldo en S3
- **THEN** crea usuarios y esquemas, carga la semilla, calcula vectores, crea las tablas de memoria y `verificar` pasa

#### Scenario: Con respaldo
- **WHEN** existe `latest.dump`
- **THEN** restaura en vez de cargar la semilla

### Requirement: Confirmación antes de actuar
Los scripts que crean o borran recursos SHALL exigir `AWS_PROFILE`, mostrar la cuenta y la región y pedir confirmación.

#### Scenario: Sin perfil
- **WHEN** se ejecuta sin `AWS_PROFILE`
- **THEN** se detiene sin llamar a AWS

### Requirement: API desplegada
La API SHALL correr en ARM64 con 0,5 vCPU y 1 GB, de 1 a 3 tareas según CPU sobre 70 %, con CORS solo para el dominio de CloudFront.

#### Scenario: Chat desplegado
- **WHEN** se envía un mensaje a `POST /chat` en la URL desplegada
- **THEN** el flujo llega por partes y termina con `finish` de razón `stop`

### Requirement: Publicación de fotos y dirección de la API
Las fotos del catálogo SHALL entregarse por CloudFront y `config.json` SHALL contener la URL vigente de la API.

#### Scenario: Nueva URL
- **WHEN** se vuelve a encender y la API cambia de dirección
- **THEN** `config.json` se actualiza y la caché se invalida
