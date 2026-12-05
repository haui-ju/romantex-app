// Único origen de datos del catálogo. Hoy lee respuestas capturadas de la API.
import details from "./fixtures/details.json" with { type: "json" };
import products from "./fixtures/products.json" with { type: "json" };
import { productSchema, productsSchema, type Fabric, type Product } from "./schema.ts";

export async function getProducts(): Promise<Fabric[]> {
  return productsSchema.parse(products).telas;
}

export async function getProduct(sku: string): Promise<Product> {
  const fabric = (await getProducts()).find((item) => item.variantes.some((variant) => variant.sku === sku));
  const variant = fabric?.variantes.find((item) => item.sku === sku);
  if (!fabric || !variant) throw new Error(`No hay datos de ejemplo para ${sku}`);

  // Se capturó un detalle por tela; el de otro color comparte ficha, datos técnicos y crédito.
  const captured = productSchema.parse(details[fabric.codigo as keyof typeof details]);
  return {
    ...captured,
    variante: { ...variant, credito: captured.variante.credito },
    otros_colores: fabric.variantes.filter((item) => item.sku !== sku),
  };
}
