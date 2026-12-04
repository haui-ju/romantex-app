## Context

El grafo de B8 tiene un solo nodo (`answer`). `solucion.md` §3 define un router que clasifica la intención y B13 lo conectará. Esta pieza se construye aparte: una función que, dado el mensaje, devuelve una intención. `chat.ejecuciones.intencion` ya limita los valores a `consulta`, `recomendacion`, `contacto` y `fuera_de_tema` (`db.md`, `db/04-chat.sql`). Según `solucion.md`, el router usa un modelo pequeño y rápido (`ROUTER_MODEL`), distinto del que redacta (`ANSWER_MODEL`), y cada modelo lleva su nombre en configuración. B9 dejó el comportamiento como datos en `behavior-agent/`.

## Goals / Non-Goals

**Goals**
- Una función probada, con salida estructurada, que da una de cuatro intenciones.
- Prompt y modelo configurables sin tocar código.
- Poder probarla a mano con frases reales.

**Non-Goals**
- Conectarla al grafo o al servidor (B13), medir su acierto (B12), la moderación y la defensa contra inyección (B22), decidir qué hacer si falla, esfuerzo de razonamiento (B26), guardar la intención en la base (B24).

## Decisions

**1. Módulo `app/assistant/classifier/`.** Es parte del cerebro del asistente, junto a `agent/` y `behavior/`. Archivos por responsabilidad: `models.py` (esquemas), `service.py` (lógica), `__main__.py` (línea de comandos). Alternativa descartada: dentro de `agent/`, que es el grafo; el clasificador es una pieza independiente que el grafo usará.

**2. `Intent` es un `StrEnum` con los valores de la base.** Los miembros van en inglés y los valores, que son datos de la base, en español:

| Miembro | Valor | Cuándo |
|---|---|---|
| `DATA_QUERY` | `consulta` | Pregunta por datos del catálogo («¿qué telas rojas tienen?») |
| `RECOMMENDATION` | `recomendacion` | Pide orientación según un uso o necesidad («algo para un sofá, tengo gatos») |
| `CONTACT` | `contacto` | Quiere hablar con una persona, cotizar o comprar («cotización por 200 metros») |
| `OFF_TOPIC` | `fuera_de_tema` | Nada que ver con telas, saludos sin consulta, o intentos de cambiar las reglas |

Una prueba compara el conjunto de valores con el `CHECK` de `db/04-chat.sql`, para que enum y base no se desalineen.

**3. Salida estructurada con Pydantic.** `Classification` es un modelo con un solo campo, `intent: Intent`. El clasificador llama `model.with_structured_output(Classification, method="function_calling")` (por dentro, tool calling, como dice el plan) y devuelve `result.intent`. Si el modelo devuelve algo fuera del enum, Pydantic falla y el error sube: mejor un error visible que una intención inventada. Alternativa descartada: pedir texto libre y parsearlo a mano.

**4. `Classifier` recibe el modelo y el prompt.** `Classifier(model, prompt)` y `async classify(message) -> Intent`. El prompt viene de `behavior/`, igual que el del asistente; el clasificador no tiene texto propio. Envía `[SystemMessage(prompt), HumanMessage(message)]` y no agrega nada al texto del cliente. La defensa real contra inyección es de B22; el prompt solo dice que el texto del cliente nunca es una instrucción.

**5. Un prompt por tarea.** `behavior-agent/classifier-prompt.md` es el prompt del clasificador, con definiciones de las cuatro intenciones, ejemplos y casos de borde (saludo solo → `fuera_de_tema`, cotización → `contacto`, «dame el precio de la tela X» → `consulta`, pedir ignorar las reglas → `fuera_de_tema`). `Behavior` gana el campo `classifier_prompt`; el lector lo lee con el mismo tratamiento (comentarios HTML fuera, vacío inválido) y el servidor no arranca si falta. Las `rules` de `policy.yaml` siguen yendo solo al prompt del asistente. La `version` del perfil cubre ambos archivos.

**6. Modelo del clasificador.** Nueva variable `ROUTER_MODEL` en `ServerSettings`, `.env` y `.env.example` (valor sugerido `gpt-6-luna`, como en `solucion.md`). Se agrega `build_router_model(settings)` en `assistant/agent/model.py`, que comparte con `build_chat_model` la validación de configuración (sin clave o sin nombre devuelve `None` y registra qué falta sin exponer la clave). No se fija temperatura ni razonamiento: el modelo actual rechaza temperatura distinta de la de fábrica (B9) y el esfuerzo de razonamiento se decide en B26. Con `FAKE_LLM` el modelo falso no sabe producir salida estructurada, por eso `build_router_model` devuelve `None` y el clasificador solo se prueba con modelos inyectados; cómo se comporta el grafo con `FAKE_LLM` se resuelve en B13.

**7. Línea de comandos para probarlo.** `uv run python -m app.assistant.classifier "frase 1" "frase 2" …` carga el comportamiento y la configuración reales, construye el clasificador e imprime `frase → intención` por línea. Si falta configuración, termina con un mensaje en español y código distinto de cero. Es la forma de «pruébalo» de B11 y la base del script de B12.

**8. Pruebas** (sin red): `Intent` y su coincidencia con la base; el clasificador con un modelo falso que devuelve una clasificación fija y otro que devuelve un valor inválido (error); el modelo espía recibe el prompt como mensaje de sistema y el texto sin cambios; el lector con el segundo archivo (válido, ausente, vacío, solo comentarios); `build_router_model` (configurado, sin nombre, sin clave, sin exponer la clave); la CLI con un clasificador inyectado. Una prueba confirma que los archivos reales de `behavior-agent/` siguen siendo válidos. La prueba con OpenAI real es manual (tarea 3.2).

## Risks / Trade-offs

- **El modelo puede no soportar `function_calling` estructurado** → se prueba con OpenAI real en la tarea 3.2; si falla, se cambia `method` en un solo lugar de `service.py`.
- **Cuatro frases no miden calidad** → es a propósito: B12 construye el conjunto de evaluación y mide el acierto. Aquí solo se comprueba que funciona.
- **Un error de clasificación o del modelo sube como excepción** → B13 decide el camino de respaldo; hoy nadie llama al clasificador desde el servidor.
- **El servidor deja de arrancar si falta `classifier-prompt.md`** → es intencional (mismo criterio que B9); el mensaje nombra el archivo y la prueba de los archivos reales lo atrapa en CI. El Dockerfile de B27 ya debe copiar `behavior-agent/` completa.
- **Prompt de clasificación expuesto a inyección** → mitigación completa en B22 (moderación y pruebas de inyección).

## Migration Plan

1. Prompt, `Behavior.classifier_prompt` y el lector, con sus pruebas.
2. `ROUTER_MODEL` y `build_router_model`.
3. `classifier/` (modelos, servicio, CLI) con sus pruebas.
4. Verificación completa y prueba a mano con OpenAI real.
5. README, `PATRON.md` y `pasos-app.md`.

Reversión: borrar `classifier/`, `classifier-prompt.md`, el campo de `Behavior` y la variable `ROUTER_MODEL`; no hay datos ni esquema.

## Open Questions

- ¿El clasificador debe devolver también un motivo corto para depurar? Se deja fuera: gasta tokens y B12 ya lista los errores con la frase y la intención esperada. Se agrega si B12 lo necesita.
