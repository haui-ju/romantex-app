import type { Fabric, Variant } from "./schema.ts";
import { coverVariant } from "./showcase.ts";

export type Filters = { text: string; family: string | null; use: string | null };

export type Match = { fabric: Fabric; variant: Variant };

export const NO_FILTERS: Filters = { text: "", family: null, use: null };

export const isFiltering = ({ text, family, use }: Filters) => Boolean(text.trim() || family || use);

const plain = (text: string) => text.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase();

function searchable(fabric: Fabric): string {
  const colors = fabric.variantes.map((variant) => variant.color);
  return plain([fabric.nombre, fabric.tipo_tejido, fabric.descripcion_corta, ...fabric.usos, ...colors].join(" "));
}

/** Las telas que cumplen todos los filtros, cada una con el color que debe mostrar. */
export function filterFabrics(fabrics: Fabric[], { text, family, use }: Filters): Match[] {
  const words = plain(text).split(/\s+/).filter(Boolean);
  return fabrics.flatMap((fabric, position) => {
    const variant = family ? fabric.variantes.find((item) => item.familia === family) : coverVariant(fabric, position);
    const matches = (!use || fabric.usos.includes(use)) && words.every((word) => searchable(fabric).includes(word));
    return variant && matches ? [{ fabric, variant }] : [];
  });
}
