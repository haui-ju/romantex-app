# embeddings Specification

## Purpose
Calcula y guarda los embeddings de las fichas y del diccionario con un único modelo fijo, y evita volver a pagarlos cuando el texto no cambió.

## Requirements

### Requirement: Embeddings de los fragmentos y del diccionario
Cada fila de `rag.fragmentos`, `diccionario_datos.tablas`, `diccionario_datos.columnas` y `diccionario_datos.ejemplos` SHALL guardar un embedding de 1536 dimensiones calculado con el modelo `text-embedding-3-small`. El modelo SHALL ser fijo: no se configura por entorno.

#### Scenario: Todo con embedding
- **WHEN** termina la carga completa
- **THEN** ninguna fila de esas cuatro tablas tiene el embedding vacío y todas tienen 1536 dimensiones

#### Scenario: Modelo fijo
- **WHEN** se revisa la configuración disponible
- **THEN** no existe una variable para cambiar el modelo de embeddings

### Requirement: No recalcular lo que no cambió
El cálculo SHALL conservar el embedding de un fragmento mientras el hash del texto de su documento no cambie, y SHALL recalcular solo los fragmentos de los documentos cuyo hash cambió o que no tienen embedding.

#### Scenario: Segunda ejecución sin cambios
- **WHEN** se ejecuta el cálculo otra vez con los mismos textos
- **THEN** no se hace ninguna llamada al servicio de embeddings

#### Scenario: Una ficha modificada
- **WHEN** cambia el texto de una sola tela
- **THEN** solo se recalculan los embeddings de los fragmentos de esa tela

### Requirement: Cálculo por lotes y errores claros
Los textos SHALL enviarse al servicio en lotes. Si falta la API key o el servicio falla, el comando SHALL detenerse con un mensaje que lo explique y SHALL dejar la base sin embeddings parciales de la tabla afectada.

#### Scenario: Sin API key
- **WHEN** se pide calcular embeddings sin `OPENAI_API_KEY`
- **THEN** el comando termina con error que indica la variable faltante y no modifica la base

#### Scenario: Falla del servicio
- **WHEN** el servicio responde con error a mitad del cálculo
- **THEN** el comando termina con error y las filas ya guardadas de esa tabla siguen siendo válidas y completas
