# herramientas-agente Specification

## Purpose

Definir de una sola forma las tools que el modelo puede usar, y el ciclo en que las elige, se ejecutan y su resultado vuelve al modelo para redactar la respuesta.

## Requirements

### Requirement: Definición y registro de tools
Cada tool SHALL tener nombre, una descripción que diga cuándo usarla y un schema Pydantic de sus argumentos, y SHALL estar en un registro único. El modelo SHALL recibir solo las tools registradas y solo estas SHALL poder ejecutarse.

#### Scenario: Tools que ve el modelo
- **WHEN** el camino de consulta llama al modelo
- **THEN** le ofrece exactamente las tools del registro

#### Scenario: Tool que no existe
- **WHEN** el modelo pide una tool que no está registrada
- **THEN** no se ejecuta nada y el modelo recibe un mensaje de error como resultado

### Requirement: Ciclo de uso de una tool
Si el modelo pide una tool, el agente SHALL ejecutarla, devolverle el resultado y volver a llamarlo. Si el modelo responde sin pedir ninguna, esa SHALL ser la respuesta.

#### Scenario: Con tool
- **WHEN** el modelo pide la conversión de 10 metros y luego redacta
- **THEN** la tool se ejecuta, el modelo recibe su resultado y la respuesta es su segunda salida

#### Scenario: Sin tool
- **WHEN** el modelo responde directamente
- **THEN** no se ejecuta ninguna tool y hay una sola llamada al modelo que redacta

### Requirement: Argumentos validados
Los argumentos que pide el modelo SHALL validarse con el schema antes de ejecutar la tool. Si no cumplen, la tool SHALL no ejecutarse y el modelo SHALL recibir el error para corregirlo.

#### Scenario: Metros negativos
- **WHEN** el modelo pide convertir -5 metros
- **THEN** la conversión no se ejecuta y el modelo recibe un error de validación

### Requirement: Límite de rondas
El agente SHALL ejecutar como máximo 3 rondas de tools por mensaje. Si el modelo pide una cuarta, la ejecución SHALL fallar como un error del agente.

#### Scenario: Modelo que no deja de pedir tools
- **WHEN** el modelo pide una tool en cada llamada
- **THEN** tras la tercera ronda la ejecución falla y el cliente recibe el error del flujo

### Requirement: Conversión de metros a yardas
El agente SHALL tener una tool que convierta metros a yardas con 1 yarda = 0,9144 metros, redondeando a dos decimales. SHALL aceptar solo cantidades mayores que 0 y de hasta 100 000 metros.

#### Scenario: Conversión
- **WHEN** se convierten 10 metros
- **THEN** el resultado es 10,94 yardas

### Requirement: Registro de la búsqueda de fichas
El registro de tools SHALL incluir `search_fabrics` solo cuando la búsqueda está configurada, y solo para el nodo de recomendación; el nodo de consulta SHALL no recibirla.

#### Scenario: Búsqueda configurada
- **WHEN** se construye el grafo con la búsqueda configurada
- **THEN** el modelo de recomendación recibe `search_fabrics` y el de consulta no

#### Scenario: Búsqueda sin configurar
- **WHEN** se construye el grafo sin búsqueda
- **THEN** ninguna tool `search_fabrics` se ofrece y el servidor arranca igual
