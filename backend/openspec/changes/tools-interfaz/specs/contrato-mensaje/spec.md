## ADDED Requirements

### Requirement: Botón con acción del frontend
El botón de `data-actions` SHALL admitir `accion`, con `nombre` y `parametros`, como alternativa a `prompt` y `url`. Cada botón SHALL tener exactamente uno de los tres. El nombre SHALL ser un identificador en minúsculas y los parámetros valores de texto o número.

#### Scenario: Botón con acción
- **WHEN** se serializa un botón con `accion` `ver_detalle` y `sku` `CHN-PRE-RUBI`
- **THEN** el JSON trae `accion.nombre` y `accion.parametros` y no trae `prompt` ni `url`

#### Scenario: Dos modos a la vez
- **WHEN** un botón trae `prompt` y `accion`
- **THEN** la validación falla
