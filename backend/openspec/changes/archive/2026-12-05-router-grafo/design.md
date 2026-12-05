# Design

## Context

Ver `proposal.md`. El grafo es `START → answer → END` sobre `MessagesState`. `ChatService` lee el flujo con `stream_mode="messages"` y filtra el nodo `answer`. `Classifier.classify` (B11) ya devuelve una `Intent` o lanza. Las partes del contrato, entre ellas `StatusPart`, existen en `api/contract/` (B10). Las dependencias van de `api/` hacia `assistant/`, nunca al revés.

## Goals / Non-Goals

**Goals**
- Ver en LangSmith y en Studio un camino distinto por intención.
- Dejar el grafo listo para llenar cada camino sin tocar los demás.

**Non-Goals**
- Contenido real de los caminos, tools, moderación, memoria, persistencia y reintentos propios.

## Decisions

**1. Forma del grafo.** `START → classify → (arista condicional por intención) → data_query | recommendation | contact | off_topic → END`. El estado extiende `MessagesState` con `intent`. Los nombres de nodo van en inglés y son los que se ven en la traza. Alternativa descartada: un solo nodo de relleno que elija el texto, que no mostraría la bifurcación ni dejaría sitio a cada camino.

**2. Los cuatro nodos salen de una misma función** que recibe el texto y devuelve un `AIMessage`. Una tabla `Intent → nombre de nodo` arma nodos y aristas. Cada change posterior reemplaza la entrada de su camino.

**3. Textos en `policy.yaml`.** `messages.understanding_status` y `messages.placeholder_replies`, un mapa cuyas claves son los valores de `Intent`; Pydantic exige las cuatro. `version` sube a 2. Cada respuesta deja claro que es provisional y qué se entendió. Alternativa descartada: textos en el código, que rompe la regla de `comportamiento-agente`.

**4. El avance sale como evento propio del grafo.** El nodo `classify` lo escribe con `get_stream_writer()` como un modelo pequeño de `assistant/agent/` (`Progress(label)`), y `ChatService` lo convierte en `StatusPart`. Así `assistant/` no importa `api/contract/`. El flujo se lee con `stream_mode=["custom", "messages"]`.

**5. El texto sale por `messages`**, que también entrega los mensajes completos que devuelve un nodo. `ChatService` acepta `AIMessage` (y sus trozos) solo de los nodos de respuesta; la llamada del clasificador queda fuera por el nombre del nodo. Cuando un camino redacte con un modelo, sus trozos llegarán por la misma vía.

**6. El error no se captura en el grafo.** Sube hasta `ChatService`, que ya emite `error` con `messages.model_error` y cierra con `finishReason: "error"`.

**7. Armado del agente en `assistant/agent/factory.py`:** `build_agent(settings, behavior)` devuelve el grafo o `None`; lo usan `main.py` y `studio.py`, que hoy repiten ese ensamblado. Con `FAKE_LLM` inyecta un clasificador falso que devuelve `consulta`; el grafo depende de un protocolo con `classify`. `build_classifier` no cambia, así los comandos de B11 y B12 siguen negándose a correr con el modelo falso.

**8. Versión del perfil:** se pone como metadato al compilar el grafo, así llega a la llamada del clasificador.

**9. `build_chat_model`, `build_system_prompt` y `ANSWER_MODEL` se conservan** con sus pruebas aunque el grafo no los use por ahora: B14 necesita un modelo que elija tools y B19 uno que redacte. El texto fijo `FAKE_REPLY` sigue siendo del modelo falso. Alternativa descartada: borrarlos y volver a escribirlos en el change siguiente.

## Risks / Trade-offs

- **El chat parece retroceder:** deja de conversar → es el plan; los caminos recuperan contenido en B17, B19 y B21.
- **Una frase mal clasificada ya afecta al usuario** → las respuestas provisionales dicen qué se entendió y B12 permite medir.
- **La clasificación suma latencia antes de la respuesta** (mediana 0,8 s con `gpt-6-luna`) → el aviso de avance sale antes de esa espera.
- **Código sin uso temporal** (decisión 9) → si B14 no lo usa, se borra en ese change.

## Migration Plan

1. Política y modelo del comportamiento.
2. Grafo, estado y armado.
3. Servicio de chat.
4. Documentación y verificación con el servidor.

Reversión: volver al grafo de un nodo y quitar los campos nuevos de la política; no hay datos ni esquema.
