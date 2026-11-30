# carga-catalogo Specification

## Purpose
Carga el catálogo de demostración y el texto de las fichas desde los CSV del generador a las tablas de `negocio` y `rag`, de forma repetible y con las rutas de imagen listas para servirse desde la CDN.

## Requirements

### Requirement: Carga de los CSV en orden
La carga SHALL leer los CSV del catálogo (`tipos_tejido`, `fibras`, `usos`, `colores`, `telas`, `tela_fibras`, `tela_usos`, `variantes`, `documentos` y `fragmentos`) y cargar sus filas respetando las llaves foráneas, con el usuario `carga`. Los ids del CSV SHALL conservarse. Los fragmentos de `rag` se escriben junto con su embedding, porque la columna no admite valores vacíos (capacidad `embeddings`).

#### Scenario: Catálogo completo
- **WHEN** se ejecuta la carga completa (catálogo y embeddings) sobre la base con la estructura creada
- **THEN** `negocio.telas` tiene 20 filas, `negocio.variantes` tiene 200, y `rag.documentos` y `rag.fragmentos` tienen las filas de sus CSV

#### Scenario: Orden de dependencias
- **WHEN** la carga corre desde una base vacía
- **THEN** ninguna fila se rechaza por una llave foránea, porque las tablas de las que dependen ya están cargadas

### Requirement: Carga repetible
La carga SHALL poder ejecutarse varias veces con el mismo resultado: actualiza las filas existentes y agrega las nuevas, sin duplicar y sin borrar el historial del chat ni los embeddings que sigan vigentes.

#### Scenario: Segunda carga idéntica
- **WHEN** se ejecuta la carga dos veces con los mismos CSV
- **THEN** los conteos y el contenido no cambian y `chat` no se toca

#### Scenario: Tela nueva
- **WHEN** los CSV traen una tela y sus variantes que no estaban
- **THEN** se agregan sin modificar las demás

### Requirement: Rutas de imagen con la base de la CDN
La carga SHALL guardar en `variantes` la URL completa de cada imagen, anteponiendo la base configurada (`CDN_BASE_URL`) a las rutas relativas del CSV. Si no hay base configurada, SHALL guardar la ruta relativa tal cual.

#### Scenario: Con base configurada
- **WHEN** `CDN_BASE_URL` es `https://cdn.ejemplo.net` y la ruta del CSV es `imagenes/CHN-PRE-RUBI.webp`
- **THEN** la base guarda `https://cdn.ejemplo.net/imagenes/CHN-PRE-RUBI.webp`

#### Scenario: Sin base configurada
- **WHEN** no hay `CDN_BASE_URL`
- **THEN** la base guarda `imagenes/CHN-PRE-RUBI.webp`

### Requirement: Validación previa del origen
Antes de escribir en la base, la carga SHALL comprobar que existen todos los CSV y que sus encabezados coinciden con las columnas de `db.md`, y SHALL detenerse indicando el archivo y el problema.

#### Scenario: CSV ausente o con otro encabezado
- **WHEN** falta un CSV o su encabezado no coincide
- **THEN** la carga termina con error que nombra el archivo y no modifica la base
