// Formas de GET /products y GET /products/{sku}; el dueño es backend/app/api/products/schemas.py.
import { z } from "zod";

const variantSchema = z.object({
  sku: z.string(),
  color: z.string(),
  familia: z.string(),
  hex: z.string(),
  tono: z.string().nullable(),
  precio_metro: z.number(),
  moneda: z.string(),
  stock_metros: z.number(),
  imagen_miniatura_url: z.string(),
  imagen_url: z.string(),
});

const fabricSchema = z.object({
  codigo: z.string(),
  nombre: z.string(),
  tipo_tejido: z.string(),
  descripcion_corta: z.string(),
  usos: z.array(z.string()),
  repelente_agua: z.boolean(),
  antimanchas: z.boolean(),
  apto_mascotas: z.boolean(),
  apto_exterior: z.boolean(),
});

const listedFabricSchema = fabricSchema.extend({ variantes: z.array(variantSchema).min(1) });

export const productsSchema = z.object({ telas: z.array(listedFabricSchema) });

const fabricDetailSchema = fabricSchema.extend({
  fibras: z.string().nullable(),
  gramaje_gm2: z.number(),
  ancho_cm: z.number(),
  martindale_ciclos: z.number().nullable(),
  solidez_luz: z.number().nullable(),
  lavado: z.string().nullable(),
});

export const productSchema = z.object({
  tela: fabricDetailSchema,
  variante: variantSchema.extend({
    credito: z.object({ autor: z.string(), fuente_url: z.string(), licencia: z.string() }),
  }),
  otros_colores: z.array(variantSchema.pick({ sku: true, color: true, hex: true, imagen_miniatura_url: true })),
  ficha: z.array(z.object({ seccion: z.enum(["descripcion", "usos", "especificaciones", "cuidado"]), texto: z.string() })),
});

export type Variant = z.infer<typeof variantSchema>;
export type Fabric = z.infer<typeof listedFabricSchema>;
export type Product = z.infer<typeof productSchema>;
