# calidad-codigo Specification

## Purpose
Reglas verificables del código del backend: linter y tipos limpios, estructura por responsabilidad con nombres en inglés, Pydantic en los bordes y una carga que se comporta igual tras ordenarla.

## Requirements

### Requirement: Linter y verificador de tipos limpios
El backend SHALL configurar `ruff` (lint y formato) y `pyright` en `pyproject.toml`, y `uv run ruff check`, `uv run ruff format --check` y `uv run pyright` SHALL terminar sin errores sobre `app/` y `tests/`. El código SHALL llevar anotaciones de tipo completas en funciones y métodos públicos.

#### Scenario: Comprobaciones limpias
- **WHEN** se ejecutan `ruff check`, `ruff format --check` y `pyright` en `backend/`
- **THEN** los tres terminan con código 0

### Requirement: Estructura por responsabilidad y nombres en inglés
El código del backend SHALL organizarse en subpaquetes por tema, con un archivo por responsabilidad (modelos, lectura, repositorio, servicio), y SHALL nombrar en inglés sus archivos, carpetas, clases, funciones y variables. Los comentarios, docstrings y mensajes al usuario SHALL estar en español. Los identificadores de la base de datos SHALL aparecer solo dentro de cadenas SQL.

#### Scenario: Sin nombres en español en el código
- **WHEN** se listan los archivos y los identificadores Python de `app/` y `tests/`
- **THEN** ninguno está en español, salvo los nombres de pasos del comando (`semilla`, `reembed`, `diccionario`, `verificar`, `todo`) y los de la base dentro de cadenas SQL

#### Scenario: Un módulo, una responsabilidad
- **WHEN** se revisa un archivo de `app/loader/`
- **THEN** contiene una sola de estas responsabilidades: modelos, lectura, repositorio SQL o servicio

### Requirement: Carga separada en semilla y mantenimiento
El paquete `app/loader` SHALL separar la semilla inicial (`seed/`) de las tareas de mantenimiento repetibles (`maintenance/`: `embeddings`, `dictionary`, `checkpointer` y `verification`), con lo compartido (`database`, configuración y errores) fuera de ambos.

#### Scenario: Carpetas de la carga
- **WHEN** se listan las carpetas de `app/loader/`
- **THEN** existen `seed/`, `maintenance/` y `database/` como paquetes separados

### Requirement: Pydantic en los bordes
La configuración desde variables de entorno, las definiciones leídas de YAML y los ejemplos del diccionario SHALL modelarse con Pydantic v2 (`pydantic-settings` para la configuración), no con dicts a mano ni dataclasses. Los nombres de las variables de entorno SHALL conservarse.

#### Scenario: Variable faltante
- **WHEN** falta `DATABASE_URL_CARGA` y se ejecuta el paso `semilla`
- **THEN** el comando sale con código 2 y el mensaje en español nombra la variable

### Requirement: Comportamiento de la carga sin cambios
La carga SHALL ejecutarse como `python -m app.loader <paso>` y `todo` SHALL ejecutar, en este orden, `semilla`, `reembed`, `diccionario`, `checkpointer` y `verificar`, con los mismos códigos de salida que antes (1 si la verificación falla, 2 por configuración, origen o conexión) y la reutilización de embeddings vigentes.

#### Scenario: Carga completa
- **WHEN** se ejecuta `python -m app.loader todo` sobre la base con la estructura creada y sin datos
- **THEN** los cinco pasos terminan bien y la base queda con 20 telas, 200 variantes y 80 fragmentos con vector

#### Scenario: Segunda carga
- **WHEN** se repite la carga completa
- **THEN** `semilla` informa que no hizo nada, no cambia ningún conteo y no se llama al servicio de embeddings

### Requirement: Servidor organizado por tema
El código del servidor bajo `app/` SHALL separarse en `api/` para los endpoints (una carpeta por tema), `common/` para lo compartido (configuración, logs, errores, trazas y documentación de la API) y `assistant/` para el agente y su comportamiento. `loader/` SHALL seguir como paquete propio de `app/`.

#### Scenario: Lo compartido y el asistente fuera de api
- **WHEN** se listan las carpetas de `app/`
- **THEN** existen `api/`, `common/`, `assistant/` y `loader/`, y no quedan `core/`, `agent/`, `behavior/`, `health/`, `chat/` ni `conversations/` al nivel de `app/`

#### Scenario: Comportamiento intacto tras reorganizar
- **WHEN** se ejecutan las pruebas del servidor tras mover los archivos
- **THEN** pasan sin modificar sus aserciones y las rutas, los campos y las respuestas son los mismos
- **WHEN** se ejecutan `ruff check`, `ruff format --check` y `pyright` en `backend/`
- **THEN** los tres terminan con código 0

### Requirement: Contenido de cada tema del servidor
Cada tema de `api/` SHALL tener `router.py` (solo HTTP) y `schemas.py` (modelos Pydantic), y `service.py` o `repository.py` únicamente cuando exista lógica o SQL que alojar. Un router SHALL no contener lógica de negocio ni SQL. Ninguna carpeta o archivo SHALL existir solo por simetría.

#### Scenario: Tema nuevo
- **WHEN** se agrega un tema al servidor
- **THEN** vive en su propia carpeta dentro de `api/` con `router.py` y `schemas.py` y se registra en `main.py`

#### Scenario: Sin carpetas por capa
- **WHEN** se listan las carpetas de `app/api/`
- **THEN** no existen carpetas por capa como `routes/` o `schemas/` y cada ruta del servidor está en la carpeta de su tema

### Requirement: Paquetes del asistente con puerta
Cada paquete de `app/assistant/` SHALL publicar en su `__init__.py` lo que otros pueden usar. El código de `app/` que está fuera de un paquete SHALL importar de su puerta y no de sus archivos internos.

#### Scenario: Salto de la puerta
- **WHEN** un módulo fuera de `classifier` importa un archivo interno de `classifier` y se ejecutan las pruebas
- **THEN** la prueba de arquitectura falla y nombra el módulo y lo importado

### Requirement: Dependencias en un solo sentido
Las dependencias dentro de `app/assistant/` SHALL ir en este orden, de arriba abajo: `agent`; `tools`; `classifier`; `sql`, `search` y `behavior`; y las piezas compartidas `llm`, `progress` e `intent`. Ningún paquete SHALL importar uno de un nivel superior ni formar un círculo.

#### Scenario: Una tool que importa el agente
- **WHEN** un módulo de `tools` importa algo de `agent` y se ejecutan las pruebas
- **THEN** la prueba de arquitectura falla y lo nombra

### Requirement: Una tool por archivo con prefijo
Cada tool del modelo SHALL vivir en su propio archivo de `assistant/tools/`, con el mismo nombre que ve el modelo, y la función que lo construye SHALL llamarse con el prefijo `tool_` (por ejemplo `tool_show_product_cards`). Solo `registry.py` SHALL importar las tools. La lógica de un servicio (texto a SQL, búsqueda, variantes) SHALL vivir en su propia caja, no dentro de `tools/`.

#### Scenario: Tool nueva
- **WHEN** se agrega una tool
- **THEN** tiene su archivo `tools/<nombre>.py`, su función `tool_<nombre>` y una línea en `registry.py`

#### Scenario: Registro como único importador
- **WHEN** se revisan los imports del asistente
- **THEN** ningún módulo fuera de `tools/` importa un archivo de tool y solo `registry.py` importa los archivos de `tools/`

### Requirement: Lo repetido de las tools en un solo lugar
El aviso de avance y la protección contra el fallo de un servicio (registrar y devolver un texto para el modelo sin propagar la excepción) SHALL estar en `tools/base.py` y no repetirse en cada tool. El comportamiento observable de cada tool SHALL ser el mismo que antes.

#### Scenario: Servicio caído
- **WHEN** el servicio de una tool falla con su error propio
- **THEN** la tool devuelve su texto de «no disponible» y no propaga la excepción

### Requirement: Nodos solo para conectar
`graph.py` SHALL limitarse a conectar nodos importados; el ciclo modelo ⇄ tools SHALL construirse con `node_tool_cycle` desde `agent/nodes/`. Cada clase de nodo SHALL vivir en su archivo y terminar en `Node`; los ayudantes de grafo SHALL empezar por `node_`.

#### Scenario: Grafo sin lógica
- **WHEN** se lee `graph.py`
- **THEN** no define clases ni helpers de ciclo, solo importa y conecta
