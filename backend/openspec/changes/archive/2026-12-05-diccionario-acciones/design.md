# Design

## Context

Ver `proposal.md`. B14 dejó el ciclo `data_query ⇄ tools` con un registro fijo (`TOOLS`). El contrato ya tiene `ActionsPart` y `Button` (`etiqueta`, `prompt` o `url`). `behavior/` lee y valida los archivos de `behavior-agent/`. `assistant/` no importa `api/`.

## Goals / Non-Goals

**Goals**
- Que sea imposible mostrar un botón que no esté en el diccionario.
- Agregar una acción editando solo el YAML.

**Non-Goals**
- Botones con URL, tarjetas, tablas, botones en caminos fijos e historial.

## Decisions

**1. Formato de `actions.yaml`.**

```yaml
actions:
  - id: convert_to_yards
    label: "Convertir {meters} m a yardas"
    prompt: "¿Cuántas yardas son {meters} metros?"
    when: Cuando el cliente habla de una cantidad en metros.
    params:
      - name: meters
        type: number
        description: Cantidad de metros
```

`when` es lo que el modelo lee para decidir. Claves en inglés, como `policy.yaml`; textos en español. Solo `prompt`: `url` se agrega cuando una acción lo use (B21).

**2. Definiciones en `behavior/actions.py`** (Pydantic): ids únicos en `snake_case` y marcadores de `label` y `prompt` iguales a los parámetros declarados. `Behavior` gana el campo `actions`. Alternativa descartada: dentro de `policy.yaml`, que mezclaría política con un catálogo que va a crecer.

**3. La tool se construye con el diccionario:** `tools/actions.py` tiene `build_show_actions(actions)`, cuya descripción lista id, `when` y parámetros. El registro pasa de la lista `TOOLS` a `build_tools(behavior)`. Alternativa descartada: un enum de ids escrito en el código, que duplicaría el YAML.

**4. Descartar, no fallar.** Los argumentos de la tool aceptan cualquier id; la validación contra el diccionario es de la tool, que arma los botones válidos y devuelve al modelo un resumen de aceptados y descartados. Los valores de parámetros llegan como texto y se validan según su tipo.

**5. Los botones viajan como artefacto de la tool** (`response_format="content_and_artifact"`): el modelo ve el resumen y los botones quedan en `ToolMessage.artifact`, como un modelo propio de `assistant/` (`ActionButton`).

**6. `ChatService` los junta y los emite al final:** toma los artefactos de los mensajes del nodo `tools`, quita repetidos, corta en 3 y, tras `text-end`, emite `ActionsPart`. Emitirlos desde la tool los pondría antes del texto. Si hay error, no se emiten.

**7. `system-prompt.md`** pide ofrecer botones cuando ayuden a seguir y no repetirlos en el texto.

## Risks / Trade-offs

- **El modelo puede no ofrecer botones, u ofrecerlos de más** → se ajusta con `when` y el prompt; se observa en la prueba real.
- **Un parámetro de texto vuelve como mensaje del usuario** → máximo 80 caracteres y pasa otra vez por el router; la defensa contra inyección es de B22.
- **Cada oferta de botones gasta una ronda de tools** → hay 3 rondas; una acción puede pedir varios botones a la vez.
- **`recommend_fabric` lleva a un camino que aún es de relleno** → es esperado hasta B19.

## Migration Plan

1. Diccionario y su validación.
2. Tool y registro.
3. Flujo del chat.
4. Documentación y verificación real.

Reversión: quitar la tool, el archivo y el campo; no hay datos ni esquema.
