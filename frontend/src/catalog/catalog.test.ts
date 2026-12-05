import assert from "node:assert/strict";
import { afterEach, mock, test } from "node:test";

import product from "../../test-data/product.json" with { type: "json" };
import products from "../../test-data/products.json" with { type: "json" };
import { filterFabrics, isFiltering, NO_FILTERS } from "./filters.ts";
import { resolveImageUrl } from "./images.ts";
import { productsSchema } from "./schema.ts";
import { CatalogError, getProduct, getProducts } from "./source.ts";

const API = "http://api.test";
const fabrics = productsSchema.parse(products).telas;
const none = { text: "", family: null, use: null };

const answer = (body: unknown, status = 200) =>
  mock.method(globalThis, "fetch", async () => new Response(JSON.stringify(body), { status }));

const failsWith = (status: number | undefined, message: RegExp) => (error: unknown) =>
  error instanceof CatalogError && error.status === status && message.test(error.message);

afterEach(() => mock.restoreAll());

test("pide la lista a la URL configurada", async () => {
  const fetch = answer(products);
  assert.equal((await getProducts(API)).length, fabrics.length);
  assert.equal(fetch.mock.calls[0]!.arguments[0], "http://api.test/products");
});

test("pide el detalle por sku", async () => {
  const fetch = answer(product);
  assert.equal((await getProduct(API, product.variante.sku)).tela.codigo, product.tela.codigo);
  assert.equal(fetch.mock.calls[0]!.arguments[0], `http://api.test/products/${product.variante.sku}`);
});

for (const status of [404, 503]) {
  test(`un ${status} conserva el mensaje de la API`, async () => {
    answer({ detail: "Mensaje de la API." }, status);
    await assert.rejects(getProduct(API, "X"), failsWith(status, /Mensaje de la API/));
  });
}

test("un error sin texto usa el mensaje genérico", async () => {
  answer({ detail: [{ msg: "x" }] }, 500);
  await assert.rejects(getProducts(API), failsWith(500, /no está disponible/));
});

test("la red caída usa el mensaje genérico", async () => {
  mock.method(globalThis, "fetch", async () => Promise.reject(new TypeError("fetch failed")));
  await assert.rejects(getProducts(API), failsWith(undefined, /no está disponible/));
});

test("no reintenta un 404 ni una espera agotada", async () => {
  mock.method(AbortSignal, "timeout", () => AbortSignal.abort());
  mock.method(globalThis, "fetch", async () => Promise.reject(new DOMException("timeout", "TimeoutError")));
  await assert.rejects(getProducts(API), (error: CatalogError) => !error.retriable);
  assert.equal(new CatalogError("x", 404).retriable, false);
  assert.equal(new CatalogError("x", 503).retriable, true);
});

test("rechaza una respuesta con otra forma", async () => {
  mock.method(console, "error", () => {});
  answer({ telas: [{ codigo: "X" }] });
  await assert.rejects(getProducts(API), failsWith(undefined, /no está disponible/));
});

test("combina color y uso y muestra ese color", () => {
  const matches = filterFabrics(fabrics, { ...none, family: "rojo", use: "cortinas" });
  assert.ok(matches.length > 0);
  for (const { fabric, variant } of matches) {
    assert.ok(fabric.usos.includes("cortinas"));
    assert.equal(variant.familia, "rojo");
  }
});

test("busca sin distinguir mayúsculas ni tildes", () => {
  const codes = filterFabrics(fabrics, { ...none, text: "ACRILICO exterior" }).map(({ fabric }) => fabric.codigo);
  assert.ok(codes.includes("EXT-ACR"));
});

test("sin coincidencias devuelve una lista vacía", () => {
  assert.deepEqual(filterFabrics(fabrics, { ...none, text: "seda marciana" }), []);
});

test("sin filtros se ven todas las telas", () => {
  assert.equal(isFiltering(NO_FILTERS), false);
  assert.equal(isFiltering({ ...NO_FILTERS, family: "negro" }), true);
  assert.equal(filterFabrics(fabrics, NO_FILTERS).length, fabrics.length);
});

test("completa solo las rutas relativas", () => {
  assert.equal(resolveImageUrl("imagenes/A.webp", "http://localhost:8080"), "http://localhost:8080/imagenes/A.webp");
  assert.equal(resolveImageUrl("https://cdn.example.com/A.webp", "http://localhost:8080"), "https://cdn.example.com/A.webp");
  assert.equal(resolveImageUrl("imagenes/A.webp"), "imagenes/A.webp");
});
