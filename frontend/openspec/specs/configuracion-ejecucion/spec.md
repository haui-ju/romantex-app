# configuracion-ejecucion Specification

## Purpose
Permite cambiar la URL de la API sin recompilar el sitio: en local sale del entorno y en AWS se reemplaza `config.json`.

## Requirements

### Requirement: Entorno local documentado
El frontend SHALL incluir un `.env.example` con todas sus variables y comentarios, y `.env` y `config.json` generados SHALL quedar fuera del repositorio.

#### Scenario: Primer arranque
- **WHEN** se copia `.env.example` a `.env` sin cambiar nada y se ejecuta `pnpm dev`
- **THEN** el sitio arranca apuntando a la API local `http://localhost:8000`

### Requirement: Generación de config.json
Antes de `dev` y de `build`, el frontend SHALL generar `config.json` con la forma `{"apiUrl": "<url>"}` a partir de `API_URL`. Una variable del proceso SHALL tener prioridad sobre `.env`.

#### Scenario: URL válida
- **WHEN** `API_URL` es `http://localhost:8000/`
- **THEN** `config.json` contiene `{"apiUrl": "http://localhost:8000"}`

#### Scenario: URL ausente o inválida
- **WHEN** `API_URL` falta o no es una URL `http` o `https`
- **THEN** el comando termina con error y un mensaje en español que nombra `API_URL`

### Requirement: Lectura al cargar
El sitio SHALL leer `config.json` al cargar, sin caché, y SHALL validarlo antes de usarlo.

#### Scenario: Reemplazo sin recompilar
- **WHEN** se cambia `apiUrl` en el `config.json` de un sitio ya compilado y se recarga la página
- **THEN** el sitio usa la URL nueva

#### Scenario: Configuración rota
- **WHEN** `config.json` no existe o no tiene un `apiUrl` válido
- **THEN** el sitio muestra un mensaje de error en español en lugar de la página
