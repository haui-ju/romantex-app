# imagen-contenedor Specification

## Purpose
Empaquetar el backend en una imagen Docker reproducible, segura por defecto y revisable, que se construye igual para ARM64 (Fargate Graviton) y para la máquina de desarrollo.

## Requirements

### Requirement: Imagen mínima y reproducible
La imagen SHALL instalar las dependencias exactas de `uv.lock` (sin las de desarrollo) y SHALL contener solo el código de la aplicación (`app/`) y el comportamiento del agente (`behavior-agent/`). SHALL NOT contener el `.env`, las pruebas, las evaluaciones, los SQL de la base, las especificaciones ni el entorno virtual local.

#### Scenario: Contenido de la imagen
- **WHEN** se lista el contenido de la imagen construida
- **THEN** existen `app/` y `behavior-agent/` y no existen `.env`, `tests/`, `evals/`, `db/` ni `openspec/`

#### Scenario: Construcción sin red de desarrollo
- **WHEN** cambia solo el código de `app/` y no `uv.lock`
- **THEN** la construcción reutiliza la capa de dependencias

### Requirement: Ejecución sin privilegios
El proceso del servidor SHALL correr con un usuario que no es administrador y SHALL escuchar en el puerto 8000 de todas las interfaces del contenedor.

#### Scenario: Usuario del proceso
- **WHEN** se consulta el usuario del contenedor en ejecución
- **THEN** no es `root`

### Requirement: Salud del contenedor
La imagen SHALL declarar un `HEALTHCHECK` que consulta `GET /health` sin necesitar herramientas externas, y el contenedor SHALL quedar `healthy` cuando el servidor responde 200.

#### Scenario: Contenedor sano
- **WHEN** el contenedor arranca con `FAKE_LLM=true`
- **THEN** `docker inspect` reporta el estado de salud `healthy`

### Requirement: Mismo comportamiento que fuera del contenedor
Con la misma configuración, el servidor en el contenedor SHALL responder igual que con `uv run`: `GET /health`, `POST /chat` con los mismos eventos y las cabeceras `X-Request-Id`. La configuración SHALL llegar solo por variables de entorno, y los logs SHALL ser JSON por defecto.

#### Scenario: Chat en el contenedor
- **WHEN** se envía un mensaje a `POST /chat` del contenedor con `FAKE_LLM=true`
- **THEN** el flujo termina con `finish` de razón `stop` y la respuesta trae `X-Request-Id`

#### Scenario: Compose con la base
- **WHEN** se ejecuta `./dev.sh up` con el `.env` completo
- **THEN** quedan en marcha la base y la API, y la API espera a que la base esté sana

### Requirement: Revisión de seguridad con Trivy
`./dev.sh scan` SHALL construir la imagen, revisarla con Trivy y revisar el Dockerfile; SHALL fallar si hay vulnerabilidades de severidad alta o crítica que ya tengan versión corregida, o configuraciones inseguras del Dockerfile.

#### Scenario: Imagen limpia
- **WHEN** la imagen no tiene vulnerabilidades altas o críticas con arreglo disponible
- **THEN** `./dev.sh scan` termina con código 0

#### Scenario: Vulnerabilidad corregible
- **WHEN** una dependencia tiene una vulnerabilidad alta con versión corregida
- **THEN** `./dev.sh scan` termina con código distinto de 0 y la lista

### Requirement: Imagen ARM64
`./dev.sh build-arm64` SHALL construir la imagen para `linux/arm64` y SHALL avisar con el comando exacto a ejecutar si la máquina no tiene activada la emulación.

#### Scenario: Arquitectura de la imagen
- **WHEN** termina `./dev.sh build-arm64`
- **THEN** la arquitectura de la imagen resultante es `arm64`
