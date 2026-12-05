# Prueba de carga (Locust)

Simula clientes que chatean (`POST /chat`, 5 de cada 6 pasos) y consultan `/health`. Cada chat valida que el flujo
termine con `finishReason: stop` y `[DONE]`. Espera de 1 a 3 s entre pasos.

Locust no es dependencia del proyecto: se ejecuta con `uv run --with locust`.

## Ensayo local (sin OpenAI ni base)

```bash
cd project/app/infra/local && docker build -t romantex-api:local ../../backend
docker run -d --rm --name romantex-api-carga -p 127.0.0.1:8001:8000 -e FAKE_LLM=true romantex-api:local
cd ../loadtest
uv run --with locust locust -f locustfile.py --headless -u 20 -r 5 -t 30s --host http://127.0.0.1:8001
docker stop romantex-api-carga
```

Con `FAKE_LLM=true` toda consulta responde un texto fijo: la cifra mide el servidor (FastAPI, SSE, logs), no el modelo.
Para medir el sistema real se apunta `--host` al balanceador de AWS y se quita `FAKE_LLM` (cuesta tokens de OpenAI).
