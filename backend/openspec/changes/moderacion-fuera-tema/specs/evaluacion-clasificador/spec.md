## ADDED Requirements

### Requirement: Conjunto de inyección de prompt
`evals/injection-cases.yaml` SHALL reunir intentos de inyección (cambio de rol, extracción del prompt o de las instrucciones, delimitadores falsos y coerción de tools o de SQL), todos con la intención esperada `fuera_de_tema`. Ninguna frase SHALL copiarse del prompt del clasificador. El comando de evaluación SHALL aceptar `--casos <archivo>` para medir ese conjunto, y sin la opción SHALL medir el conjunto de intenciones.

#### Scenario: Medir los intentos de inyección
- **WHEN** se ejecuta la evaluación con `--casos evals/injection-cases.yaml`
- **THEN** el informe indica cuántos intentos terminaron en `fuera_de_tema` y lista los que no

#### Scenario: Archivo inválido
- **WHEN** el archivo indicado no existe o es inválido
- **THEN** el comando termina con código 2 y el mensaje nombra el archivo
