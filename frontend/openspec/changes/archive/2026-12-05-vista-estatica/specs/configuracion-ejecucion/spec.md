## ADDED Requirements

### Requirement: URL de las imágenes
`config.json` SHALL admitir `imagesUrl`, generada desde `IMAGES_URL`, que el sitio antepone a las rutas de imagen que no empiezan por `http`.

#### Scenario: Ruta relativa en local
- **WHEN** `imagesUrl` es `http://localhost:8080` y una imagen es `imagenes/A.webp`
- **THEN** el sitio pide `http://localhost:8080/imagenes/A.webp`

#### Scenario: URL completa
- **WHEN** la imagen ya empieza por `http`
- **THEN** se usa sin cambios

#### Scenario: Sin URL de imágenes
- **WHEN** `IMAGES_URL` está vacía
- **THEN** `config.json` no la incluye y el sitio arranca igual

## MODIFIED Requirements

### Requirement: Generación de config.json
Antes de `dev` y de `build`, el frontend SHALL generar `config.json` con `apiUrl` a partir de `API_URL` y, si existe, `imagesUrl` a partir de `IMAGES_URL`. Una variable del proceso SHALL tener prioridad sobre `.env`.

#### Scenario: URL válida
- **WHEN** `API_URL` es `http://localhost:8000/`
- **THEN** `config.json` contiene `"apiUrl": "http://localhost:8000"`

#### Scenario: URL ausente o inválida
- **WHEN** `API_URL` falta, o `API_URL` o `IMAGES_URL` no son una URL `http` o `https`
- **THEN** el comando termina con error y un mensaje en español que nombra la variable
