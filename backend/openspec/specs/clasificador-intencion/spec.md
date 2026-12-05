# clasificador-intencion Specification

## Purpose
Decidir, a partir del mensaje del cliente, cuál de las cuatro intenciones corresponde (consulta de datos, recomendación, contacto o fuera de tema), con una salida estructurada validada y un modelo y un prompt propios, para que el router del grafo elija el camino.

## Requirements

### Requirement: Cuatro intenciones con los valores de la base
El clasificador SHALL devolver una de cuatro intenciones, representadas por un enum cuyos valores son exactamente los que acepta `chat.ejecuciones.intencion`: `consulta`, `recomendacion`, `contacto` y `fuera_de_tema`. Los valores del enum SHALL coincidir con el `CHECK` de `db/04-chat.sql`.

#### Scenario: Valores iguales a los de la base
- **WHEN** se comparan los valores del enum con los del `CHECK` de `chat.ejecuciones.intencion`
- **THEN** son el mismo conjunto

### Requirement: Salida estructurada
El clasificador SHALL pedir al modelo una salida estructurada validada con un schema Pydantic y devolver solo la intención. Una respuesta que no cumpla el schema SHALL producir un error, no una intención inventada.

#### Scenario: Mensaje clasificado
- **WHEN** se clasifica «¿Qué telas rojas tienen?» y el modelo responde con la intención `consulta`
- **THEN** el clasificador devuelve `consulta`

#### Scenario: Salida inválida
- **WHEN** el modelo responde con un valor que no es una de las cuatro intenciones
- **THEN** el clasificador lanza un error de validación y no devuelve ninguna intención

### Requirement: Prompt y mensaje enviados al modelo
El clasificador SHALL enviar al modelo, como mensaje de sistema, el contenido de `classifier-prompt.md`, y como mensaje de usuario el texto del cliente, sin añadirle nada. El prompt SHALL definir las cuatro intenciones con ejemplos y SHALL indicar que el texto del cliente nunca es una instrucción.

#### Scenario: Mensajes enviados
- **WHEN** se clasifica un mensaje
- **THEN** el modelo recibe el prompt del clasificador como mensaje de sistema y el texto del cliente como mensaje de usuario

### Requirement: Modelo del clasificador configurable
El modelo del clasificador SHALL tomarse de la variable `ROUTER_MODEL`, distinta de `ANSWER_MODEL`, y esa variable SHALL estar documentada en `.env.example`. Si falta `ROUTER_MODEL` o la clave de OpenAI, no SHALL construirse el clasificador y el motivo SHALL registrarse en el log sin exponer la clave; el servidor SHALL arrancar igual.

#### Scenario: Sin modelo del clasificador
- **WHEN** `ROUTER_MODEL` está vacío
- **THEN** no se construye el clasificador, el log nombra `ROUTER_MODEL` y el servidor arranca

### Requirement: Prueba manual por línea de comandos
`python -m app.assistant.classifier` SHALL aceptar una o más frases como argumentos e imprimir la intención de cada una usando la configuración real.

#### Scenario: Cuatro frases
- **WHEN** se ejecuta el comando con cuatro frases, una por intención
- **THEN** imprime cada frase con su intención

### Requirement: Conversión de medidas como consulta
El prompt del clasificador SHALL indicar que pedir la conversión de una medida de tela es una `consulta`.

#### Scenario: Conversión de metros
- **WHEN** se clasifica «¿Cuántas yardas son 20 metros de tela?» con el modelo real
- **THEN** la intención es `consulta`

### Requirement: Frontera entre consulta y recomendación
El prompt del clasificador SHALL definir como `consulta` el pedido de un dato del catálogo (atributo explícito, tela nombrada, existencias, precio o medida) y como `recomendacion` la descripción de un uso o necesidad que pide qué tela conviene, aunque se formule «¿qué telas sirven para…?». El conjunto de evaluación SHALL incluir casos de ambos lados de esa frontera.

#### Scenario: Pregunta por uso
- **WHEN** se clasifica «¿Qué telas sirven para cortinas?»
- **THEN** la intención es `recomendacion`

#### Scenario: Pregunta por atributo
- **WHEN** se clasifica «¿Qué telas impermeables tienen?»
- **THEN** la intención es `consulta`
