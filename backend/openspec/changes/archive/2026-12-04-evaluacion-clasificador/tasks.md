# Tasks

## 1. Conjunto de evaluación

- [x] 1.1 Crear `app/assistant/classifier/evaluation/` con `models.py` (`EvalCase`, `EvalSet`), `errors.py` y `reader.py` (YAML validado con Pydantic, errores en español que nombran el archivo); probar el caso válido y archivo ausente, YAML roto, clave desconocida, intención inexistente, frase vacía, frase repetida y conjunto vacío
- [x] 1.2 Crear `evals/intent-cases.yaml` con unas 40 frases (al menos 10 por intención, con casos de borde, faltas y lenguaje coloquial, siguiendo los criterios del prompt); probar sobre el archivo real que es válido, cumple el mínimo y no repite frases de `classifier-prompt.md`

## 2. Medición e informe

- [x] 2.1 Agregar `CaseResult` y `EvaluationResult` y crear `service.py` (clasifica con hasta 4 llamadas a la vez, conserva el orden, un fallo guarda solo el tipo de error); probar con un clasificador falso que acierta, yerra y falla
- [x] 2.2 Crear `report.py` (modelo, versión del perfil, acierto global y por intención, errores o aviso de que no hay); probar el texto con y sin errores y con una llamada fallida
- [x] 2.3 Crear `__main__.py` (códigos de salida 0, 1 y 2, trazas como en B11) y compartir con `classifier/__main__.py` el mensaje de «no configurado»; probar los tres códigos, que con archivo inválido no se llama al modelo y que las pruebas del comando de B11 siguen pasando

## 3. Documentación

- [x] 3.1 Actualizar README (cómo correr la evaluación, agregar frases y comparar modelos con `ROUTER_MODEL`; avisar que gasta saldo) y `PATRON.md` (`classifier/evaluation/`, `evals/` y su fila en «Dónde nace cada pieza»); verificar que el comando documentado corre tal como está escrito

## 4. Verificación

- [x] 4.1 Ejecutar `ruff check`, `ruff format --check`, `pyright` y `pytest` (suite completa con `REQUIRE_DATABASE=1`, sin `OPENAI_API_KEY`) y confirmar con el resumen real que nada se omite ni llama a OpenAI
- [x] 4.2 Correr la evaluación con OpenAI real y entregar al usuario el informe completo (modelo, versión, acierto y errores) sin modificar el prompt ni las frases para mejorar la cifra
- [x] 4.3 Actualizar la fila B12 de `pasos-app.md` y verificar que el estado coincide con `openspec list`
