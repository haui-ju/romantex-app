# Design

## Context

Ver `proposal.md`. B11 dejó `Classifier.classify(mensaje) -> Intent`, `build_classifier(settings, behavior)` (devuelve `None` si falta configuración) y un comando que clasifica frases sueltas. El modelo sale de `ROUTER_MODEL` y el prompt de `behavior-agent/classifier-prompt.md`. CI corre `pytest` sin clave de OpenAI.

## Goals / Non-Goals

**Goals**
- Una cifra de acierto repetible, con el detalle suficiente para saber qué corregir.
- Agregar frases sin tocar código.

**Non-Goals**
- Datasets o experimentos de LangSmith, umbrales, históricos de resultados, latencia o costo por corrida y ajustes al prompt.

## Decisions

**1. Frases en `backend/evals/intent-cases.yaml`.** Son datos, fuera de `app/`, como `behavior-agent/`; la carpeta `evals/` podrá recibir las preguntas del Text-to-SQL (B17). Formato:

```yaml
cases:
  - phrase: "¿Tienen gabardina azul marino?"
    expected: consulta
```

Alternativas descartadas: una lista en Python (mezcla datos y código) y un dataset de LangSmith (exige cuenta y clave para medir).

**2. Subpaquete `app/assistant/classifier/evaluation/`**, un archivo por responsabilidad: `models.py` (`EvalCase`, `EvalSet`, `CaseResult`, `EvaluationResult` con las cuentas), `reader.py` (lee y valida el YAML), `errors.py` (`InvalidEvalSet`), `service.py` (clasifica los casos), `report.py` (arma el texto) y `__main__.py` (ensambla y decide el código de salida). Alternativa descartada: un script suelto, que no tendría tipos ni pruebas con la misma estructura.

**3. Validación con Pydantic.** `EvalCase.expected` es `Intent`, con `extra="forbid"`; `EvalSet` exige al menos un caso y rechaza frases repetidas. El mínimo de 10 por intención y no copiar el prompt son propiedades del archivo del repositorio: las comprueba una prueba, no el lector, para poder evaluar conjuntos pequeños en las pruebas.

**4. Pocas llamadas a la vez.** `service.py` clasifica con un `asyncio.Semaphore` de 4: es bastante más rápido que una por una sin acercarse a los límites de la cuenta. El resultado conserva el orden del archivo. Los reintentos son los que ya trae el cliente de OpenAI.

**5. Un fallo no corta la corrida.** Cada caso captura su excepción y guarda solo el nombre del tipo: el mensaje de un error de autenticación puede traer parte de la clave. Códigos de salida: `0` medición completa, `1` alguna llamada falló (la cifra no es fiable), `2` configuración o archivo inválidos.

**6. El informe identifica la corrida** con `ROUTER_MODEL` y `policy.version`, que cubre el prompt del clasificador. Para comparar modelos basta la variable de entorno, que manda sobre `.env`: `ROUTER_MODEL=gpt-6-luna uv run python -m app.assistant.classifier.evaluation`. No se agregan opciones al comando.

**7. Se reutiliza lo de B11:** `build_classifier`, `configure_tracing` y el mensaje de «no configurado», que pasa a una constante compartida por los dos comandos.

**8. Pruebas sin red:** el lector (válido y cada caso inválido), las cuentas y el informe, la evaluación con un clasificador falso que acierta, yerra y falla, los códigos de salida del comando y el archivo real (validez, mínimo por intención, sin frases del prompt).

## Risks / Trade-offs

- **40 frases son una muestra pequeña** (una frase vale 2,5 puntos) → sirve para detectar errores gruesos y comparar; se agregan frases reales cuando aparezcan.
- **Las frases las escribe quien escribió el prompt** → no se copian sus ejemplos y se incluyen casos ambiguos, mensajes con faltas y lenguaje coloquial; aun así la cifra es optimista frente a usuarios reales.
- **Ajustar el prompt contra este mismo conjunto infla el acierto** → cualquier ajuste posterior debe corregir una regla, no memorizar la frase que falló.
- **El resultado varía entre corridas** porque el modelo no es determinista → el informe lleva modelo y versión; una diferencia de una o dos frases no es una mejora.
