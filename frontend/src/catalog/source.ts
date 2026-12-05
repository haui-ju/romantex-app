// Único origen de datos del catálogo: la API.
import type { z } from "zod";

import { productSchema, productsSchema, type Fabric, type Product } from "./schema.ts";

const TIMEOUT_MS = 10_000;
const UNAVAILABLE = "El catálogo no está disponible por ahora.";

/** Fallo al leer el catálogo, con un mensaje que se puede mostrar al cliente. */
export class CatalogError extends Error {
  readonly status: number | undefined;
  readonly retriable: boolean;

  constructor(message = UNAVAILABLE, status?: number, { retriable = status !== 404 } = {}) {
    super(message);
    this.name = "CatalogError";
    this.status = status;
    this.retriable = retriable;
  }
}

async function request<T>(url: string, schema: z.ZodType<T>, signal?: AbortSignal): Promise<T> {
  const timeout = AbortSignal.timeout(TIMEOUT_MS);
  const response = await fetch(url, { signal: signal ? AbortSignal.any([signal, timeout]) : timeout }).catch(() => {
    throw new CatalogError(UNAVAILABLE, undefined, { retriable: !timeout.aborted });
  });
  const body: unknown = await response.json().catch(() => null);

  if (!response.ok) {
    // La API explica sus errores en español en `detail`.
    const detail = (body as { detail?: unknown } | null)?.detail;
    throw new CatalogError(typeof detail === "string" ? detail : undefined, response.status);
  }

  const result = schema.safeParse(body);
  if (!result.success) {
    console.error(`Respuesta inesperada de ${url}`, result.error);
    throw new CatalogError();
  }
  return result.data;
}

export async function getProducts(apiUrl: string, signal?: AbortSignal): Promise<Fabric[]> {
  return (await request(`${apiUrl}/products`, productsSchema, signal)).telas;
}

export function getProduct(apiUrl: string, sku: string, signal?: AbortSignal): Promise<Product> {
  return request(`${apiUrl}/products/${encodeURIComponent(sku)}`, productSchema, signal);
}
