import assert from "node:assert/strict";
import { test } from "node:test";

import details from "./fixtures/details.json" with { type: "json" };
import { filterFabrics } from "./filters.ts";
import { resolveImageUrl } from "./images.ts";
import { productSchema } from "./schema.ts";
import { getProduct, getProducts } from "./source.ts";

const fabrics = await getProducts();
const none = { text: "", family: null, use: null };

test("los datos de ejemplo cumplen la forma de la API", () => {
  assert.equal(Object.keys(details).length, fabrics.length);
  Object.values(details).forEach((detail) => productSchema.parse(detail));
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
  const names = filterFabrics(fabrics, { ...none, text: "ACRILICO exterior" }).map(({ fabric }) => fabric.codigo);
  assert.ok(names.includes("EXT-ACR"));
});

test("sin coincidencias devuelve una lista vacía", () => {
  assert.deepEqual(filterFabrics(fabrics, { ...none, text: "seda marciana" }), []);
});

test("el detalle de otro color lleva sus datos y los demás colores", async () => {
  const fabric = fabrics[0]!;
  const variant = fabric.variantes.at(-1)!;
  const product = await getProduct(variant.sku);
  assert.equal(product.variante.precio_metro, variant.precio_metro);
  assert.equal(product.tela.codigo, fabric.codigo);
  assert.ok(product.otros_colores.every((other) => other.sku !== variant.sku));
  await assert.rejects(getProduct("NO-EXISTE"));
});

test("completa solo las rutas relativas", () => {
  assert.equal(resolveImageUrl("imagenes/A.webp", "http://localhost:8080"), "http://localhost:8080/imagenes/A.webp");
  assert.equal(resolveImageUrl("https://cdn.example.com/A.webp", "http://localhost:8080"), "https://cdn.example.com/A.webp");
  assert.equal(resolveImageUrl("imagenes/A.webp"), "imagenes/A.webp");
});
