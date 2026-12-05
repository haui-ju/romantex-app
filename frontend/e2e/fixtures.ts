// Cada prueba corre contra una API y unas imágenes simuladas en el navegador: sin backend ni OpenAI.
import { test as base, expect, type Route } from "@playwright/test";

import detail from "../test-data/product.json" with { type: "json" };
import list from "../test-data/products.json" with { type: "json" };

const SITE = "http://localhost:3100";
const API = "http://api.test";
const IMAGES = "http://images.test";
const PIXEL = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mN8z8BQDwAEhQGAhWBb1QAAAABJRU5ErkJggg==", "base64");

const variants = list.telas.flatMap((fabric) => fabric.variantes.map((variant) => ({ fabric, variant })));
const first = list.telas.find((fabric) => fabric.codigo === detail.tela.codigo)!.variantes[0]!;

export const card = {
  id: 1,
  sku: first.sku,
  nombre: detail.tela.nombre,
  color: first.color,
  precio_metro: first.precio_metro,
  moneda: first.moneda,
  imagen_miniatura_url: first.imagen_miniatura_url,
  imagen_url: first.imagen_url,
};

const sse = (events: object[]) => `${events.map((event) => `data: ${JSON.stringify(event)}\n\n`).join("")}data: [DONE]\n\n`;

export const answer = sse([
  { type: "start", messageId: "msg_1" },
  { type: "start-step" },
  { type: "data-status", data: { etiqueta: "Buscando telas para ti…" }, transient: true },
  { type: "text-start", id: "t" },
  { type: "text-delta", id: "t", delta: "Te recomiendo **esta tela**:\n\n- resistente\n- suave" },
  { type: "text-end", id: "t" },
  { type: "data-product_cards", data: { items: [card] } },
  {
    type: "data-actions",
    data: {
      botones: [
        { etiqueta: `Ver detalle de ${card.nombre}`, accion: { nombre: "ver_detalle", parametros: { sku: card.sku } } },
        { etiqueta: "Comparar", prompt: "Compara las telas" },
      ],
    },
  },
  { type: "finish-step" },
  { type: "finish", finishReason: "stop" },
]);

export const failedAnswer = sse([
  { type: "start", messageId: "msg_2" },
  { type: "error", errorText: "No pude generar la respuesta." },
  { type: "data-contact", data: { etiqueta: "Hablar con un asesor", url: "https://wa.me/51999999999", motivo: "x" } },
  { type: "finish", finishReason: "error" },
]);

type Backend = {
  /** Cambia lo que responde la API simulada. */
  catalogDown: boolean;
  productGone: boolean;
  history: object[];
  reply: string;
  /** Cuerpos recibidos por `POST /chat`. */
  sent: unknown[];
};

const headers = { "access-control-allow-origin": SITE, "access-control-allow-headers": "content-type" };
const json = (route: Route, body: unknown, status = 200) => route.fulfill({ status, headers, json: body });

function respond(route: Route, backend: Backend) {
  const { pathname } = new URL(route.request().url());
  if (pathname === "/chat") {
    backend.sent.push(route.request().postDataJSON());
    return route.fulfill({ headers: { ...headers, "x-vercel-ai-ui-message-stream": "v1" }, contentType: "text/event-stream", body: backend.reply });
  }
  if (pathname === "/conversations/1/messages") return json(route, { mensajes: backend.history });
  if (pathname === "/products") {
    return backend.catalogDown ? json(route, { detail: "El catálogo no está disponible por ahora." }, 503) : json(route, list);
  }
  const match = variants.find(({ variant }) => pathname === `/products/${variant.sku}`);
  if (!match || backend.productGone) return json(route, { detail: "Esa tela no existe o no está a la venta." }, 404);
  const { variantes, ...fabric } = match.fabric;
  return json(route, {
    ...detail,
    tela: { ...detail.tela, ...fabric },
    variante: { ...match.variant, credito: detail.variante.credito },
    otros_colores: variantes.filter((variant) => variant.sku !== match.variant.sku),
  });
}

export const test = base.extend<{ backend: Backend }>({
  backend: [
    async ({ page }, provide) => {
      const backend: Backend = { catalogDown: false, productGone: false, history: [], reply: answer, sent: [] };
      const unexpected: string[] = [];
      const crashes: string[] = [];
      page.on("pageerror", (error) => crashes.push(error.message));
      await page.route(
        (url) => url.origin !== SITE,
        (route) => {
          unexpected.push(route.request().url());
          return route.abort();
        },
      );
      await page.route(`${SITE}/config.json`, (route) => json(route, { apiUrl: API, imagesUrl: IMAGES }));
      await page.route(`${IMAGES}/**`, (route) => route.fulfill({ contentType: "image/png", body: PIXEL }));
      await page.route(`${API}/**`, (route) => respond(route, backend));
      await provide(backend);
      expect(unexpected, "peticiones sin simular").toEqual([]);
      expect(crashes, "errores de la página").toEqual([]);
    },
    { auto: true },
  ],
});

export { expect };
