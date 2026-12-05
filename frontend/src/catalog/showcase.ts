// Decisiones de escaparate: qué telas abren el mosaico, con qué color y cuáles se destacan en la portada.
import type { Fabric, Variant } from "./schema.ts";

// Las fotos más expresivas van primero y las más flojas al final.
const FIRST = ["TER-MAT", "PAN-FIN", "CHN-SOF", "EXT-SOL", "LIN-RUS", "ECO-PRE", "LON-ALG", "BOU-NUB", "MIC-GAM", "LIN-NAT"];
const LAST = ["BLK-TOT", "CHN-PRE", "TER-REA", "JAC-DAM", "JAC-GEO"];
const FEATURED = ["TER-MAT", "PAN-FIN", "CHN-SOF", "LIN-RUS"];

const FAMILY_HEX: Record<string, string> = {
  rojo: "#9B1B30",
  azul: "#2C4F86",
  gris: "#8A8D93",
  beige: "#D8C3A5",
  verde: "#1E7B5A",
  negro: "#1B1B1F",
  blanco: "#F6F6F4",
  marrón: "#6F4A36",
  amarillo: "#C9A227",
  rosa: "#CF7F95",
};

function rank({ codigo }: Fabric): number {
  if (LAST.includes(codigo)) return FIRST.length + 2;
  const position = FIRST.indexOf(codigo);
  return position === -1 ? FIRST.length + 1 : position;
}

export function inShowcaseOrder(fabrics: Fabric[]): Fabric[] {
  return [...fabrics].sort((a, b) => rank(a) - rank(b));
}

function chroma({ hex }: Variant): number {
  const channels = [1, 3, 5].map((start) => parseInt(hex.slice(start, start + 2), 16));
  return Math.max(...channels) - Math.min(...channels);
}

/** Color de portada de una tela: uno de los más vivos, alternando según la posición para que el mosaico varíe. */
export function coverVariant(fabric: Fabric, position: number): Variant {
  const vivid = [...fabric.variantes].sort((a, b) => chroma(b) - chroma(a));
  return vivid[(position * 2) % Math.min(vivid.length, 6)]!;
}

export function featuredFabrics(fabrics: Fabric[]): Fabric[] {
  const featured = FEATURED.flatMap((code) => fabrics.filter((fabric) => fabric.codigo === code));
  return featured.length > 0 ? featured : fabrics.slice(0, FEATURED.length);
}

export function colorFamilies(fabrics: Fabric[]): { name: string; hex: string }[] {
  const variants = fabrics.flatMap((fabric) => fabric.variantes);
  const names = [...new Set(variants.map((variant) => variant.familia))];
  const order = Object.keys(FAMILY_HEX);
  return names
    .sort((a, b) => order.indexOf(a) - order.indexOf(b))
    .map((name) => ({ name, hex: FAMILY_HEX[name] ?? variants.find((variant) => variant.familia === name)!.hex }));
}
