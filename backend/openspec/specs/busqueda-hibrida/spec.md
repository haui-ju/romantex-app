# busqueda-hibrida Specification

## Purpose
Encontrar las telas que mejor responden a una necesidad escrita en lenguaje natural, combinando filtros exactos del catálogo con la búsqueda por significado y por palabras en las fichas.

## Requirements

### Requirement: Telas ordenadas por relevancia
La búsqueda SHALL devolver telas sin repetir, ordenadas de más a menos relevantes, cada una con su identificador, nombre, puntaje y las secciones de su ficha, de la más cercana a la consulta a la menos. SHALL devolver 5 como máximo si no se pide otro límite.

#### Scenario: Una consulta
- **WHEN** se busca «tela para sofá resistente a mascotas»
- **THEN** devuelve hasta 5 telas distintas con su ficha, ordenadas por puntaje

### Requirement: Combinación de significado y palabras
La búsqueda SHALL ordenar las telas por parecido de significado y, aparte, por coincidencia de palabras en español, y SHALL combinar ambos órdenes con RRF (suma de `1/(60 + puesto)`). Una tela SHALL poder aparecer aunque solo esté en uno de los dos.

#### Scenario: Presente en ambos
- **WHEN** una tela queda primera por significado y primera por palabras
- **THEN** queda primera en el resultado, con más puntaje que una que solo está en un orden

#### Scenario: Sin palabras en común
- **WHEN** ninguna ficha comparte palabras con la consulta
- **THEN** el resultado se ordena solo por significado

### Requirement: Palabras sin exigirlas todas
La búsqueda por palabras SHALL considerar coincidencia con cualquiera de las palabras significativas de la consulta.

#### Scenario: Frase completa
- **WHEN** se busca «algo para un sofá, tengo gatos» y una ficha habla de sofás pero no de gatos
- **THEN** esa ficha coincide por palabras

### Requirement: Filtros exactos
Los filtros SHALL ser opcionales y aplicarse antes de ordenar: apta para mascotas, apta para exterior, antimanchas, repelente al agua, uso, familia de color y precio máximo por metro. Toda tela devuelta SHALL tener al menos una variante a la venta, y los filtros de color y precio SHALL cumplirse en una misma variante.

#### Scenario: Mascotas y precio
- **WHEN** se busca con apta para mascotas y precio máximo 60
- **THEN** todas las telas son aptas para mascotas y tienen una variante a la venta de 60 o menos

#### Scenario: Nada cumple
- **WHEN** los filtros no los cumple ninguna tela
- **THEN** devuelve una lista vacía

### Requirement: Solo fichas con vector
Las secciones sin embedding SHALL no participar en ninguna de las dos búsquedas ni devolverse.

#### Scenario: Ficha recién editada
- **WHEN** una tela tiene todas sus secciones sin vector
- **THEN** no aparece en los resultados

### Requirement: Configuración y fallos
La búsqueda SHALL usar la conexión del usuario `app` y el modelo de `EMBEDDING_MODEL`. Si falta configuración SHALL no construirse y nombrar lo que falta sin valores; si la base no responde SHALL fallar con un mensaje en español sin datos de la conexión.

#### Scenario: Base apagada
- **WHEN** la base no responde
- **THEN** el error dice que no se pudo buscar y no muestra la contraseña

### Requirement: Prueba manual por línea de comandos
`python -m app.assistant.search "<consulta>"` SHALL aceptar los filtros como opciones e imprimir las telas en orden con su puntaje, su puesto en cada búsqueda y el inicio de su ficha más cercana.

#### Scenario: Con filtros
- **WHEN** se ejecuta con una consulta y `--mascotas --precio-max 60`
- **THEN** imprime solo telas que cumplen, numeradas

#### Scenario: Sin resultados
- **WHEN** nada cumple
- **THEN** lo dice y termina con código 0
