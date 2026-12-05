# Proposal

## Why

B11 construyó el clasificador de intención y solo se probó con unas pocas frases. `solucion.md` dice que la calidad del router es clave, y `indice.md` pide reportar sus aciertos por intención. Antes de conectarlo al grafo (B13) hay que saber cuánto acierta y en qué falla, y poder repetir la medición al cambiar el prompt o el modelo.

## What Changes

- **Conjunto de evaluación** en `backend/evals/intent-cases.yaml`: unas 40 frases de cliente con su intención esperada, al menos 10 por intención, con casos de borde y sin repetir los ejemplos del prompt.
- **Script de evaluación**, `uv run python -m app.assistant.classifier.evaluation`: clasifica cada frase con el modelo real e imprime el modelo y la versión del perfil, el porcentaje de acierto global, los aciertos por intención y la lista de errores (frase, esperada, obtenida).
- **Se lanza a mano con OpenAI real, nunca en CI.** Las pruebas automáticas usan un modelo falso y validan el archivo de frases sin red.
- **Trazas:** si LangSmith está encendido en `.env`, cada frase queda como una traza, como en el comando de B11.
- **Fuera de alcance:** datasets y experimentos de LangSmith; un umbral mínimo que haga fallar el script; guardar los resultados en un archivo; corregir el prompt según los errores (se decide al ver el resultado); conectar el clasificador al grafo (B13); evaluar el Text-to-SQL (B17).

## Capabilities

### New Capabilities
- `evaluacion-clasificador`: medir a mano el acierto del clasificador de intención sobre un conjunto de frases con su intención esperada.

### Modified Capabilities

## Impact

- **Código:** nuevo `backend/app/assistant/classifier/evaluation/`; el comando de `classifier/` comparte con él el mensaje de «no configurado»; nuevo `backend/evals/intent-cases.yaml`; README, `PATRON.md` y `pasos-app.md`.
- **Pruebas:** nuevas, sin red: lectura y validación del archivo de frases, cálculo del acierto, informe y comando con un clasificador falso.
- **Dependencias:** ninguna nueva.
- **API, servidor y base de datos:** sin cambios.
- **Costo:** cada corrida hace una llamada a OpenAI por frase.
