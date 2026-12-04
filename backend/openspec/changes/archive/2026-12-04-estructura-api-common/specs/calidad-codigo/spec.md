## MODIFIED Requirements

### Requirement: Servidor organizado por tema
El código del servidor bajo `app/` SHALL separarse en tres zonas: `api/` para los endpoints (una carpeta por tema, por ejemplo `health/`, `chat/`, `conversations/`), `common/` para lo compartido (configuración, logs, errores, trazas y documentación de la API) y `assistant/` para el agente y su comportamiento (`agent/`, `behavior/` y los módulos que se sumen). Cada tema de `api/` SHALL tener `router.py` (solo HTTP) y `schemas.py` (modelos Pydantic), y `service.py` o `repository.py` únicamente cuando exista lógica o SQL que alojar. `loader/` SHALL seguir como paquete propio de `app/`. Un router SHALL no contener lógica de negocio ni SQL. Ninguna carpeta o archivo SHALL existir solo por simetría.

#### Scenario: Tema nuevo
- **WHEN** se agrega un tema al servidor
- **THEN** vive en su propia carpeta dentro de `api/` con `router.py` y `schemas.py` y se registra en `main.py`

#### Scenario: Sin carpetas por capa
- **WHEN** se listan las carpetas de `app/api/`
- **THEN** no existen carpetas por capa como `routes/` o `schemas/` y cada ruta del servidor está en la carpeta de su tema

#### Scenario: Lo compartido y el asistente fuera de api
- **WHEN** se listan las carpetas de `app/`
- **THEN** existen `api/`, `common/`, `assistant/` y `loader/`, y no quedan `core/`, `agent/`, `behavior/`, `health/`, `chat/` ni `conversations/` al nivel de `app/`

#### Scenario: Comportamiento intacto tras reorganizar
- **WHEN** se ejecutan las pruebas del servidor tras mover los archivos
- **THEN** pasan sin modificar sus aserciones y las rutas, los campos y las respuestas son los mismos
- **WHEN** se ejecutan `ruff check`, `ruff format --check` y `pyright` en `backend/`
- **THEN** los tres terminan con código 0
