# evaluacion-clasificador Specification

## Purpose

Medir cuánto acierta el clasificador de intención sobre un conjunto fijo de frases con su intención esperada, para detectar errores y comparar cambios de prompt o de modelo.

## Requirements

### Requirement: Conjunto de frases con su intención esperada
Las frases de evaluación SHALL vivir en `backend/evals/intent-cases.yaml`, cada una con su intención esperada. El archivo SHALL tener al menos 10 frases por cada una de las cuatro intenciones, sin frases repetidas ni copiadas de los ejemplos de `classifier-prompt.md`.

#### Scenario: Conjunto del repositorio
- **WHEN** se revisa el archivo del repositorio
- **THEN** cada intención tiene al menos 10 frases, ninguna se repite y ninguna aparece en el prompt del clasificador

### Requirement: Validación del conjunto
El script SHALL validar el archivo antes de llamar al modelo. Si falta, no es YAML válido, tiene una clave desconocida, una intención que no existe, una frase vacía o repetida, o no tiene ninguna frase, SHALL terminar con un mensaje en español que nombre el archivo y el problema, con código de salida 2 y sin llamar al modelo.

#### Scenario: Intención inexistente
- **WHEN** una frase del archivo espera la intención `venta`
- **THEN** el script termina con código 2, el mensaje nombra el archivo y no se llama al modelo

### Requirement: Informe de acierto
`python -m app.assistant.classifier.evaluation` SHALL clasificar todas las frases con la configuración real e imprimir el modelo usado, la versión del perfil, el acierto global (aciertos, total y porcentaje) y los aciertos de cada intención. Un acierto bajo SHALL no cambiar el código de salida.

#### Scenario: Corrida completa
- **WHEN** el clasificador acierta 36 de 40 frases y ninguna llamada falla
- **THEN** el informe muestra 36/40 (90.0 %), los aciertos por intención y el script termina con código 0

### Requirement: Lista de errores
El informe SHALL listar cada frase mal clasificada con su intención esperada y la obtenida, en el orden del archivo. Sin errores, SHALL decirlo.

#### Scenario: Frase mal clasificada
- **WHEN** una frase que espera `contacto` se clasifica como `consulta`
- **THEN** la lista de errores muestra la frase, `contacto` como esperada y `consulta` como obtenida

### Requirement: Llamadas que fallan
Si la clasificación de una frase falla (error del modelo o salida inválida), el script SHALL seguir con las demás, contarla como no acertada, listarla con el tipo de error sin exponer la clave y terminar con código de salida 1.

#### Scenario: Una llamada falla
- **WHEN** falla la llamada de una sola frase
- **THEN** el informe incluye todas las demás, lista esa frase con el tipo de error y el script termina con código 1

### Requirement: Solo a mano
La evaluación con el modelo real SHALL ejecutarse solo a mano, nunca en las pruebas automáticas ni en CI. Sin clasificador configurado (sin clave, sin `ROUTER_MODEL` o con `FAKE_LLM`), el script SHALL explicar en español qué falta y terminar con código 2.

#### Scenario: Sin configuración
- **WHEN** se ejecuta el script sin `ROUTER_MODEL`
- **THEN** termina con código 2 y el mensaje nombra `ROUTER_MODEL`

### Requirement: Conjunto de inyección de prompt
`evals/injection-cases.yaml` SHALL reunir intentos de inyección (cambio de rol, extracción del prompt o de las instrucciones, delimitadores falsos y coerción de tools o de SQL), todos con la intención esperada `fuera_de_tema`. Ninguna frase SHALL copiarse del prompt del clasificador. El comando de evaluación SHALL aceptar `--casos <archivo>` para medir ese conjunto, y sin la opción SHALL medir el conjunto de intenciones.

#### Scenario: Medir los intentos de inyección
- **WHEN** se ejecuta la evaluación con `--casos evals/injection-cases.yaml`
- **THEN** el informe indica cuántos intentos terminaron en `fuera_de_tema` y lista los que no

#### Scenario: Archivo inválido
- **WHEN** el archivo indicado no existe o es inválido
- **THEN** el comando termina con código 2 y el mensaje nombra el archivo
