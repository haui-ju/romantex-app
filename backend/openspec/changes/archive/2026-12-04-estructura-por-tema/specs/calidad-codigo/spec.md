## ADDED Requirements

### Requirement: Servidor organizado por tema
El código del servidor bajo `app/` SHALL agruparse en una carpeta por tema (por ejemplo `health/`, `chat/`, `conversations/`), cada una con `router.py` (solo HTTP) y `schemas.py` (modelos Pydantic), y con `service.py` o `repository.py` únicamente cuando exista lógica o SQL que alojar. Lo compartido (configuración, logs y errores) SHALL vivir en `core/`. Un router SHALL no contener lógica de negocio ni SQL. Ninguna carpeta o archivo SHALL existir solo por simetría.

#### Scenario: Tema nuevo
- **WHEN** se agrega un tema al servidor
- **THEN** vive en su propia carpeta con `router.py` y `schemas.py` y se registra en `main.py`

#### Scenario: Sin carpetas por capa
- **WHEN** se listan las carpetas de `app/`
- **THEN** no existen carpetas por capa como `api/routes/` o `api/schemas/` y cada ruta del servidor está en la carpeta de su tema

#### Scenario: Comportamiento intacto tras reorganizar
- **WHEN** se ejecutan las pruebas del servidor tras mover los archivos
- **THEN** pasan sin modificar sus aserciones y las rutas, los campos y las respuestas son los mismos
