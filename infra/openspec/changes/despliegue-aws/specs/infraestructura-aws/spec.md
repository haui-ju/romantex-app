# Spec Delta

## Purpose
Definir como plantillas la red, los almacenes y los permisos permanentes del asistente en AWS.

## ADDED Requirements

### Requirement: Recursos como código y etiquetados
Todos los recursos SHALL crearse con CloudFormation o con los scripts del repositorio, en `us-east-2`, con la etiqueta `project=romantex`. SHALL NOT crearse un NAT Gateway.

#### Scenario: Inventario
- **WHEN** se ejecuta `check.sh` con la aplicación encendida
- **THEN** lista los recursos etiquetados y ninguno es un NAT Gateway

### Requirement: Acceso restringido
RDS SHALL estar en subredes privadas, sin acceso público y solo accesible desde las tareas por el puerto 5432. Las tareas de la API SHALL aceptar tráfico solo del ALB. El bucket del sitio SHALL ser privado y leerse solo por CloudFront.

#### Scenario: Acceso directo
- **WHEN** se pide un objeto del bucket por su URL de S3 o se intenta conectar a RDS desde internet
- **THEN** ambos se rechazan

### Requirement: Secretos en SSM
Las contraseñas, URL de conexión y la clave de OpenAI SHALL guardarse como `SecureString` en SSM, sin aparecer en plantillas, imágenes ni salidas de los scripts. Cada tarea SHALL leer solo los suyos.

#### Scenario: Plantillas limpias
- **WHEN** se revisan las plantillas y la definición de la tarea
- **THEN** solo hay referencias a parámetros

### Requirement: Validación local
`validate.sh` SHALL revisar las plantillas con cfn-lint y Trivy y los scripts con shellcheck, y SHALL fallar ante errores o hallazgos altos o críticos.

#### Scenario: Revisión
- **WHEN** se ejecuta sin cuenta de AWS
- **THEN** termina con código 0 si no hay hallazgos

### Requirement: Consulta de la base sin hacerla pública
`tunnel.sh` SHALL abrir un puerto local hacia RDS a través de una tarea dentro de la VPC y SHALL apagarla al cerrar. RDS SHALL seguir sin acceso público.

#### Scenario: Cierre
- **WHEN** se cierra el túnel
- **THEN** la tarea puente queda detenida
