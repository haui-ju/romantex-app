# integracion-continua Specification

## Purpose
Detecta antes de integrar los errores y secretos del frontend y mantiene sus dependencias al día.

## Requirements

### Requirement: Verificación del frontend
En cada pull request o push a `dev` o `main` que cambie el frontend, GitHub Actions SHALL ejecutar lint, comprobación de tipos, pruebas, `build` y gitleaks, sin secretos ni llamadas a OpenAI.

#### Scenario: Error de tipos
- **WHEN** un pull request introduce un error de tipos en `frontend/`
- **THEN** el flujo del frontend falla

#### Scenario: Cambio ajeno
- **WHEN** un pull request solo modifica `backend/`
- **THEN** el flujo del frontend no se ejecuta

### Requirement: Versiones fijadas y actualizaciones
Las acciones SHALL estar fijadas por commit completo y Dependabot SHALL proponer actualizaciones semanales hacia `dev`, sin subir de versión mayor el AI SDK.

#### Scenario: Nueva versión mayor del AI SDK
- **WHEN** se publica una versión mayor nueva de `ai` o `@ai-sdk/react`
- **THEN** Dependabot no abre un pull request para ella

### Requirement: Recorridos en cada cambio
El flujo del frontend SHALL ejecutar los recorridos de Playwright en los mismos eventos que el resto de la verificación.

#### Scenario: Recorrido roto
- **WHEN** un pull request rompe un recorrido
- **THEN** el flujo del frontend falla
