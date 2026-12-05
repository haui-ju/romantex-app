# Design

## Context

Ver `proposal.md`. El grafo de B13 es `START → classify → cuatro caminos → END`, con nodos de relleno. `build_chat_model` y `build_system_prompt` se conservaron para este change. `ChatService` ya transmite por trozos lo que escriben los nodos de respuesta y filtra los demás por nombre de nodo.

## Goals / Non-Goals

**Goals**
- Aprender el ciclo modelo → tool → modelo con las piezas estándar de LangChain y LangGraph.
- Que agregar una tool sea escribir su archivo y sumarla al registro.

**Non-Goals**
- Tools que toquen la base o la interfaz, avisos de avance por tool, memoria y reintentos.

## Decisions

**1. Forma del grafo.**

```
START → classify → data_query ⇄ tools
                   data_query → END
                 → recommendation | contact | off_topic → END
```

La arista condicional que sale de `data_query` usa `tools_condition`: con `tool_calls` va a `tools`; sin ellas, a `END`. `tools` es un `ToolNode` de LangGraph con el registro. Alternativas descartadas: `create_react_agent`, que esconde el ciclo que se quiere aprender; y un ciclo escrito a mano, que repite lo que `ToolNode` ya resuelve.

**2. Paquete `app/assistant/tools/`:** un archivo por tool (`units.py`: función con `@tool` y su schema Pydantic) y `registry.py` con la lista `TOOLS`, la única que usan el modelo (`bind_tools`) y el `ToolNode`.

**3. El nodo que redacta** vive en `assistant/agent/data_query.py`: recibe el modelo con las tools ya enlazadas y el prompt de `build_system_prompt`, y llama con `[SystemMessage(prompt), *state["messages"]]`. El prompt no se guarda en el estado.

**4. Errores.** Se usa el comportamiento de fábrica de `ToolNode`: argumentos inválidos o tool desconocida vuelven al modelo como `ToolMessage` de error; una excepción dentro de la tool sube y `ChatService` emite el error del flujo.

**5. Límite de rondas** con `recursion_limit` de LangGraph, calculado desde `MAX_TOOL_ROUNDS = 3` y fijado junto a los metadatos al compilar. Al superarlo LangGraph lanza `GraphRecursionError`. Alternativa descartada: contar rondas en el estado, más código para lo mismo.

**6. Modelo falso.** `FakeListChatModel` no admite `bind_tools`; con `FAKE_LLM` se usa una subclase que lo acepta y se devuelve a sí misma, así nunca pide tools. Para las pruebas del ciclo, un modelo falso de pruebas devuelve mensajes con `tool_calls` en secuencia.

**7. `build_agent`** construye clasificador y modelo, y devuelve `None` si falta cualquiera; llama a ambos antes de decidir para que el log nombre todo lo que falta.

**8. Streaming.** `data_query` sigue siendo un nodo de respuesta: sus trozos de texto salen igual. Los trozos que solo piden una tool no traen texto y los `ToolMessage` son del nodo `tools`, así que ninguno llega al cliente.

**9. Política y prompts.** `placeholder_replies` exige exactamente las tres intenciones que siguen de relleno. `system-prompt.md` menciona la conversión; `classifier-prompt.md` la pone en `consulta`; `evals/intent-cases.yaml` suma frases de conversión distintas de los ejemplos. `version: 3`.

## Risks / Trade-offs

- **`ANSWER_MODEL` podría no admitir tools con la configuración actual** → se prueba con OpenAI real antes de cerrar.
- **El camino de consulta vuelve a conversar sin datos del catálogo** y podría inventar → las reglas de la política lo prohíben; los datos reales llegan en B17.
- **El modelo puede calcular sin usar la tool** → el prompt pide usarla; se comprueba en la traza.
- **Texto escrito antes de pedir una tool** quedaría pegado al posterior en la misma respuesta → es poco frecuente; se revisa en la prueba real.
- **La tool de ejemplo es temporal en valor, no en forma** → puede quedarse; no estorba a la de SQL.

## Migration Plan

1. Tool y registro.
2. Política y prompts.
3. Grafo, modelos y armado.
4. Documentación y verificación real.

Reversión: devolver `data_query` al nodo de relleno y borrar `assistant/tools/`; no hay datos ni esquema.
