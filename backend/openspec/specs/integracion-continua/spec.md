# integracion-continua Specification

## Purpose
Verificar el backend de forma automática en cada pull request y push a `dev` o `main` (calidad, pruebas con PostgreSQL y pgvector sin OpenAI, escaneo de secretos), con los mismos controles en local mediante `pre-commit` y con las dependencias vigiladas por Dependabot.

## Requirements

### Requirement: Verificación en cada cambio del backend
Cada pull request hacia `dev` o `main`, y cada push a esas ramas, que modifique el backend, el catálogo de datos o el propio flujo SHALL ejecutar tres comprobaciones independientes: calidad (lint, formato y tipos), pruebas y escaneo de secretos. Un cambio que no toque esas carpetas SHALL no ejecutar el flujo. Si cualquier comprobación falla, el flujo SHALL terminar en rojo y nombrar cuál falló.

#### Scenario: Cambio que rompe el formato
- **WHEN** un pull request deja una línea sin formatear en `backend/`
- **THEN** la comprobación de calidad falla y las demás siguen ejecutándose

#### Scenario: Cambio ajeno al backend
- **WHEN** un push modifica solo archivos de `frontend/`
- **THEN** el flujo del backend no se ejecuta

#### Scenario: Ejecuciones repetidas
- **WHEN** se hace un segundo push a la misma rama mientras el flujo anterior sigue corriendo
- **THEN** la ejecución anterior se cancela y solo corre la más reciente

### Requirement: Pruebas contra una base real, sin OpenAI
El flujo SHALL ejecutar toda la suite contra un PostgreSQL con pgvector que tenga la misma estructura de roles, esquemas y permisos que el entorno local. El flujo SHALL no leer ningún secreto del repositorio de GitHub, SHALL no recibir clave de OpenAI y SHALL generar las claves de la base en cada ejecución. Ninguna prueba SHALL llamar al servicio de OpenAI.

#### Scenario: Suite completa en el flujo
- **WHEN** corre la comprobación de pruebas
- **THEN** las pruebas de integración se ejecutan (ninguna se omite por falta de base) y pasan

#### Scenario: Sin clave de OpenAI
- **WHEN** se revisa el flujo
- **THEN** no define ni referencia `OPENAI_API_KEY` ni ningún secreto de GitHub

### Requirement: Conexión de las pruebas por variables de entorno
Las pruebas de integración SHALL tomar el servidor, el puerto y las claves de la base de variables de entorno cuando estén definidas, y de `infra/local/.env` cuando no lo estén. Las variables de entorno SHALL tener prioridad. Si faltan datos de conexión, las pruebas de integración SHALL omitirse con un motivo legible en lugar de fallar.

#### Scenario: Entorno del flujo
- **WHEN** las variables de la base están definidas y no existe `infra/local/.env`
- **THEN** las pruebas de integración se conectan con esas variables

#### Scenario: Entorno local
- **WHEN** no hay variables de entorno y existe `infra/local/.env`
- **THEN** las pruebas usan los valores de ese archivo como hasta ahora

### Requirement: Escaneo de secretos
El flujo SHALL escanear todo el historial del repositorio con gitleaks y fallar si encuentra un secreto. El mismo escaneo SHALL ejecutarse en cada commit local mediante `pre-commit`. Los archivos `.env` reales SHALL seguir fuera del control de versiones.

#### Scenario: Clave en un commit
- **WHEN** un commit contiene una clave de API con formato reconocible
- **THEN** `pre-commit` rechaza el commit y el flujo también falla si el commit llega a GitHub

### Requirement: Controles locales equivalentes
`pre-commit` SHALL ejecutar en cada commit `ruff` (lint y formato) y gitleaks, y `pyright` antes de cada push, con las mismas versiones de las herramientas que usa el flujo.

#### Scenario: Commit con error de lint
- **WHEN** se intenta hacer commit de un archivo de `backend/` con un error de `ruff`
- **THEN** `pre-commit` rechaza el commit y muestra el error

### Requirement: Versiones fijas y dependencias vigiladas
Las acciones de GitHub SHALL fijarse por commit completo y las herramientas por versión. Dependabot SHALL proponer cada semana actualizaciones de las dependencias de Python del backend y de las acciones de GitHub, agrupando las menores y los parches.

#### Scenario: Acción sin fijar
- **WHEN** se revisa el flujo
- **THEN** cada acción usada referencia un commit completo y no una etiqueta móvil como `v4`

#### Scenario: Nueva versión disponible
- **WHEN** una dependencia del backend o una acción publica una versión nueva
- **THEN** Dependabot abre un pull request hacia `dev` con la actualización
