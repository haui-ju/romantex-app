"""Prueba de carga del asistente: clientes simulados que chatean y consultan /health.

Se ejecuta contra una API con FAKE_LLM=true (sin OpenAI ni base): mide el servidor, no al modelo. Ver README.md.
"""

import json
import uuid

from locust import HttpUser, between, task

QUESTIONS = ("¿Qué telas rojas tienen?", "hola", "quiero cotizar 50 metros", "tela para sofá con gatos")


class Customer(HttpUser):
    wait_time = between(1, 3)

    @task(5)
    def chat(self) -> None:
        question = QUESTIONS[uuid.uuid4().int % len(QUESTIONS)]
        with self.client.post("/chat", json={"mensaje": question}, name="POST /chat", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"estado {response.status_code}")
                return
            lines = [line[6:] for line in response.text.splitlines() if line.startswith("data: ")]
            if not lines or lines[-1] != "[DONE]":
                response.failure("el flujo no terminó con [DONE]")
                return
            finish = [json.loads(line) for line in lines[:-1] if '"type":"finish"' in line.replace(" ", "")]
            if not finish or finish[-1].get("finishReason") != "stop":
                response.failure("el flujo no terminó con finishReason=stop")

    @task(1)
    def health(self) -> None:
        self.client.get("/health", name="GET /health")
