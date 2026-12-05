# Spec Delta

## MODIFIED Requirements

### Requirement: Descarte de peticiones inválidas
La API SHALL descartar toda acción con un id que no esté en el diccionario, con parámetros faltantes o sobrantes, con un número que no sea mayor que 0 o con un texto vacío o de más de 160 caracteres. Las demás SHALL mantenerse, el descarte SHALL registrarse en el log y el modelo SHALL saber cuáles se descartaron.

#### Scenario: Id inventado
- **WHEN** el modelo pide `recommend_fabric` y `comprar_ahora`
- **THEN** solo se muestra el botón de `recommend_fabric` y `comprar_ahora` queda registrado como descartado
