// Partes de un mensaje del asistente; el dueño del contrato es backend/app/api/contract/parts.py.
import { z } from "zod";

const productSchema = z.object({
  id: z.number(),
  sku: z.string(),
  nombre: z.string(),
  color: z.string(),
  precio_metro: z.number(),
  moneda: z.string(),
  imagen_miniatura_url: z.string(),
  imagen_url: z.string(),
});

const comparisonSchema = z
  .object({
    columnas: z.array(z.string()).min(2),
    filas: z.array(z.object({ atributo: z.string(), valores: z.array(z.string()) })).min(1),
  })
  .refine(({ columnas, filas }) => filas.every((fila) => fila.valores.length === columnas.length));

const buttonSchema = z.object({
  etiqueta: z.string().min(1),
  prompt: z.string().optional(),
  url: z.string().optional(),
  accion: z.object({ nombre: z.string(), parametros: z.record(z.string(), z.union([z.string(), z.number()])) }).optional(),
});

const partSchema = z.discriminatedUnion("type", [
  z.object({ type: z.literal("text"), text: z.string() }),
  z.object({ type: z.literal("data-product_cards"), data: z.object({ items: z.array(productSchema).min(1) }) }),
  z.object({ type: z.literal("data-comparison_table"), data: comparisonSchema }),
  z.object({ type: z.literal("data-actions"), data: z.object({ botones: z.array(buttonSchema).min(1) }) }),
  z.object({
    type: z.literal("data-contact"),
    data: z.object({ etiqueta: z.string().min(1), url: z.string(), motivo: z.string() }),
  }),
]);

export const statusSchema = z.object({ etiqueta: z.string().min(1) });

export type AssistantPart = z.infer<typeof partSchema>;
export type Product = Extract<AssistantPart, { type: "data-product_cards" }>["data"]["items"][number];
export type Comparison = Extract<AssistantPart, { type: "data-comparison_table" }>["data"];
type Button = z.infer<typeof buttonSchema>;

/** La parte si cumple el contrato; null si no se puede dibujar. */
export function parsePart(part: unknown): AssistantPart | null {
  return partSchema.safeParse(part).data ?? null;
}

export function isWebUrl(url: string): boolean {
  return URL.canParse(url) && ["http:", "https:"].includes(new URL(url).protocol);
}

export type VisibleButton = { label: string } & (
  | { kind: "prompt"; prompt: string }
  | { kind: "link"; url: string }
  | { kind: "detail"; sku: string }
);

function toVisibleButton({ etiqueta: label, prompt, url, accion }: Button): VisibleButton | null {
  if (prompt) return { label, kind: "prompt", prompt };
  if (url) return isWebUrl(url) ? { label, kind: "link", url } : null;
  const sku = accion?.nombre === "ver_detalle" ? accion.parametros.sku : undefined;
  return typeof sku === "string" ? { label, kind: "detail", sku } : null;
}

/** Los botones que el sitio sabe ejecutar de forma segura. */
export function visibleButtons(buttons: Button[]): VisibleButton[] {
  return buttons.flatMap((button) => toVisibleButton(button) ?? []);
}
