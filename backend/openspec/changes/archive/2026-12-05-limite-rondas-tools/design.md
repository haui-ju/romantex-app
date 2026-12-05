# Design

## Context

`graph.py` limita las rondas con `recursion_limit`, calculado desde `MAX_TOOL_ROUNDS = 3`. Cada tool, de datos o de presentación, cuesta una ronda.

## Goals / Non-Goals

**Goals:** que una respuesta que usa las tools como pide el prompt no falle; que todo fallo deje evidencia.

**Non-Goals:** cambiar prompts, modelos o la memoria de largo plazo.

## Decisions

**1. El cupo se aplica al ofrecer las tools.** `agent/nodes/budget.py` mira los mensajes del turno y devuelve qué tools quedan: las de datos mientras haya menos de 3 rondas con datos; cada tool de presentación mientras no haya mostrado nada; ninguna al llegar a 6 rondas. Sin tools disponibles el modelo se llama con `tool_choice="none"`. *Descartado:* subir el número (el fallo se corre a la ronda siguiente).

**2. `recursion_limit` queda como red de seguridad**, calculado desde el total de 6.

**3. La intención se toma del flujo.** El servicio suma el modo `updates` de LangGraph: de ahí salen la intención y la traza. *Descartado:* deducirla del nodo que habló (no existe si falla antes del texto).

**4. Respuesta fallida.** Se guarda el texto que salió más el mensaje de error de la política. El botón de WhatsApp de emergencia sigue sin guardarse.

**5. Traza en `api/chat/trace.py`:** nodo, milisegundos, intención, tools pedidas y estado de cada resultado. Sin argumentos ni contenidos: pueden llevar texto del cliente. El nodo del modelo registra las tools ofrecidas y las rondas usadas.

## Risks / Trade-offs

- [Hasta 6 rondas: más latencia y tokens en el peor caso] → tope fijo y visible en el log.
- [Una tool de presentación que falla puede reintentarse] → acotado por el total de 6.
