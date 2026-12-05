import asyncio
import json
import logging

import httpx
import pytest
from fastapi import FastAPI

from app.common.logging import JsonFormatter, RequestIdFilter, RequestLogMiddleware, TextFormatter
from app.common.request_context import request_id

pytestmark = pytest.mark.anyio


def record(message: str = "hola", exc_info=None, **extra) -> logging.LogRecord:
    made = logging.LogRecord("app.test", logging.INFO, __file__, 1, message, None, exc_info)
    made.__dict__.update(extra)
    return made


def test_a_json_line_has_time_level_logger_and_message():
    line = json.loads(JsonFormatter().format(record("Consulta lista")))
    assert line["level"] == "INFO" and line["logger"] == "app.test" and line["message"] == "Consulta lista"
    assert line["time"].endswith("+00:00") and "request_id" not in line


def test_the_request_id_is_copied_into_the_line():
    token = request_id.set("abc123")
    try:
        made = record()
        RequestIdFilter().filter(made)
    finally:
        request_id.reset(token)
    assert json.loads(JsonFormatter().format(made))["request_id"] == "abc123"


def test_an_exception_goes_into_a_field_without_breaking_the_json():
    try:
        raise ValueError('con "comillas"\ny salto de línea')
    except ValueError:
        import sys

        made = record("falló", exc_info=sys.exc_info())
    line = json.loads(JsonFormatter().format(made))
    assert "ValueError" in line["exc"] and "comillas" in line["exc"]


def test_a_metrics_record_is_its_own_object_so_cloudwatch_recognizes_it():
    payload = {"_aws": {"Timestamp": 1}, "Intent": "consulta"}
    assert json.loads(JsonFormatter().format(record(emf=payload))) == payload


def test_a_metrics_record_carries_the_request_id_to_link_it_with_the_log_lines():
    payload = {"_aws": {"Timestamp": 1}, "Intent": "consulta"}
    line = json.loads(JsonFormatter().format(record(emf=payload, request_id="abc123")))
    assert line == {**payload, "request_id": "abc123"}


def test_the_text_format_keeps_the_readable_line_and_adds_the_id():
    assert TextFormatter().format(record("hola", request_id="abc")).endswith("app.test: hola [abc]")
    assert TextFormatter().format(record("hola", request_id=None)).endswith("app.test: hola")


def build_app(seen: list[str | None]) -> FastAPI:
    app = FastAPI()
    app.add_middleware(RequestLogMiddleware)

    @app.get("/who/{name}")
    async def who(name: str) -> dict[str, str | None]:
        # Cede el control: la otra petición corre en medio y no debe pisar este identificador.
        await asyncio.sleep(0.01)
        seen.append(request_id.get())
        return {"id": request_id.get()}

    return app


async def test_the_response_carries_the_request_id_of_the_log():
    seen: list[str | None] = []
    transport = httpx.ASGITransport(app=build_app(seen))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/who/ana")
    assert response.headers["X-Request-Id"] == response.json()["id"] == seen[0]


async def test_two_parallel_requests_do_not_mix_their_ids():
    seen: list[str | None] = []
    transport = httpx.ASGITransport(app=build_app(seen))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        first, second = await asyncio.gather(client.get("/who/a"), client.get("/who/b"))
    ids = {first.headers["X-Request-Id"], second.headers["X-Request-Id"]}
    assert len(ids) == 2 and first.json()["id"] == first.headers["X-Request-Id"]
    assert second.json()["id"] == second.headers["X-Request-Id"]
    assert request_id.get() is None  # al terminar no queda ningún identificador pegado


async def test_a_line_written_while_the_stream_is_sent_carries_the_request_id():
    from fastapi.responses import StreamingResponse

    app = FastAPI()
    app.add_middleware(RequestLogMiddleware)
    stream_logger = logging.getLogger("app.test_stream")
    stream_logger.setLevel(logging.INFO)  # sin esto el INFO no se emite y el filtro nunca corre

    @app.get("/stream")
    async def stream() -> StreamingResponse:
        async def body():
            # Igual que el agente dentro de POST /chat: escribe cuando la respuesta ya empezó.
            stream_logger.info("dentro del stream")
            yield "dato"

        return StreamingResponse(body())

    seen: list[str | None] = []
    stream_logger.addFilter(lambda made: seen.append(request_id.get()) or True)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/stream")
    assert seen[0] == response.headers["X-Request-Id"]


async def test_the_openai_sdk_retries_show_up_in_the_log_with_the_request_id():
    import io

    import openai

    from app.common.logging import log_sdk_retries

    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.addFilter(RequestIdFilter())
    handler.setFormatter(JsonFormatter())
    log_sdk_retries(handler)
    sdk = logging.getLogger("openai._base_client")
    token = request_id.set("req-77")
    # Un puerto cerrado: falla al conectar, así que reintenta una vez y se rinde, sin tocar a OpenAI.
    client = openai.AsyncOpenAI(api_key="sk-prueba", base_url="http://127.0.0.1:1/v1", max_retries=1, timeout=2)
    try:
        with pytest.raises(openai.APIConnectionError):
            await client.moderations.create(model="m", input="texto-privado")
    finally:
        request_id.reset(token)
        sdk.removeHandler(handler)
    lines = [json.loads(line) for line in stream.getvalue().splitlines()]
    retries = [line for line in lines if "Retrying request" in line["message"]]
    assert len(retries) == 1 and retries[0]["request_id"] == "req-77"
    assert "texto-privado" not in stream.getvalue()
