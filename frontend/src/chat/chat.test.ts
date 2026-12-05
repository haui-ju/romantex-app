import assert from "node:assert/strict";
import { afterEach, mock, test } from "node:test";

import type { UIMessage, UIMessageChunk } from "ai";

import { parsePart, visibleButtons } from "./contract.ts";
import { errorMessage } from "./errors.ts";
import { getHistory } from "./history.ts";
import { AssistantTransport } from "./transport.ts";

const API = "http://api.test";
const message: UIMessage = { id: "1", role: "user", parts: [{ type: "text", text: "¿Qué telas rojas tienen?" }] };

const respond = (response: () => Response) => mock.method(globalThis, "fetch", async () => response());

const sse = (...events: object[]) =>
  new Response(`${events.map((event) => `data: ${JSON.stringify(event)}\n\n`).join("")}data: [DONE]\n\n`);

const send = () =>
  new AssistantTransport(API).sendMessages({
    chatId: "1",
    messages: [message],
    trigger: "submit-message",
    messageId: undefined,
    abortSignal: undefined,
  });

async function read(stream: ReadableStream<UIMessageChunk>): Promise<string[]> {
  const types: string[] = [];
  for await (const chunk of stream) types.push(chunk.type);
  return types;
}

afterEach(() => mock.restoreAll());

test("envía solo el último mensaje como `mensaje`", async () => {
  const fetch = respond(() => sse({ type: "start", messageId: "m" }, { type: "finish" }));
  await read(await send());
  const [url, init] = fetch.mock.calls[0]!.arguments as unknown as [string, RequestInit];
  assert.equal(url, "http://api.test/chat");
  assert.deepEqual(JSON.parse(init.body as string), { mensaje: "¿Qué telas rojas tienen?" });
});

test("entrega el error después del contacto que llega tras él", async () => {
  respond(() =>
    sse(
      { type: "start", messageId: "m" },
      { type: "error", errorText: "No pude generar la respuesta." },
      { type: "data-contact", data: { etiqueta: "Hablar", url: "https://wa.me/1", motivo: "x" } },
      { type: "finish" },
    ),
  );
  assert.deepEqual(await read(await send()), ["start", "data-contact", "finish", "error"]);
});

test("un estado de error trae el mensaje de la API", async () => {
  respond(() => new Response(JSON.stringify({ detail: "El asistente no está configurado todavía." }), { status: 503 }));
  await assert.rejects(send(), /no está configurado/);
});

test("la red caída se explica en español", async () => {
  mock.method(globalThis, "fetch", async () => Promise.reject(new TypeError("fetch failed")));
  await assert.rejects(send(), /No pude conectar/);
  assert.match(errorMessage(new TypeError("network error")), /No pude conectar/);
});

test("lee el historial y falla con 503", async () => {
  respond(() => Response.json({ mensajes: [message] }));
  assert.equal((await getHistory(API))[0]!.role, "user");
  mock.restoreAll();
  respond(() => Response.json({ detail: "El historial no está disponible por ahora." }, { status: 503 }));
  await assert.rejects(getHistory(API), /historial/);
});

test("omite las partes que no cumplen el contrato", () => {
  assert.equal(parsePart({ type: "text", text: "Hola" })?.type, "text");
  assert.equal(parsePart({ type: "data-product_cards", data: { items: [] } }), null);
  assert.equal(
    parsePart({ type: "data-comparison_table", data: { columnas: ["a", "b"], filas: [{ atributo: "x", valores: ["1"] }] } }),
    null,
  );
  assert.equal(parsePart({ type: "step-start" }), null);
});

test("muestra solo los botones que puede ejecutar", () => {
  const buttons = visibleButtons([
    { etiqueta: "Comparar", prompt: "Compara" },
    { etiqueta: "Web", url: "https://example.com" },
    { etiqueta: "Malo", url: "javascript:alert(1)" },
    { etiqueta: "Ver", accion: { nombre: "ver_detalle", parametros: { sku: "CHN-PRE-RUBI" } } },
    { etiqueta: "Raro", accion: { nombre: "borrar_todo", parametros: {} } },
  ]);
  assert.deepEqual(buttons.map((button) => button.kind), ["prompt", "link", "detail"]);
});
