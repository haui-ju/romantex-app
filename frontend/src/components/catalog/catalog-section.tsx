import { X } from "lucide-react";
import type { Dispatch, SetStateAction } from "react";

import { colorFamilies, filterFabrics, isFiltering, NO_FILTERS, type Fabric, type Filters } from "@/catalog";

import styles from "./catalog-section.module.css";
import { FabricTile } from "./fabric-tile";
import { FilterBar } from "./filter-bar";

type Props = {
  fabrics: Fabric[];
  filters: Filters;
  onFilters: Dispatch<SetStateAction<Filters>>;
  onOpen: (sku: string) => void;
};

// El mosaico repite un patrón de 7 piezas; la primera es la grande y pide la foto completa.
const PATTERN_LENGTH = 7;

export function CatalogSection({ fabrics, filters, onFilters, onOpen }: Readonly<Props>) {
  const matches = filterFabrics(fabrics, filters);

  return (
    <section id="catalogo" className={styles.section}>
      <div className={styles.head}>
        <h2>Catálogo</h2>
        <div>
          <p aria-live="polite">
            {matches.length > 0 ? `${matches.length} telas` : "Ninguna tela coincide: prueba otro color o uso"}
          </p>
          {isFiltering(filters) && (
            <button type="button" onClick={() => onFilters(NO_FILTERS)}>
              <X size={16} strokeWidth={1.6} aria-hidden="true" />
              Borrar filtros
            </button>
          )}
        </div>
      </div>
      <FilterBar
        families={colorFamilies(fabrics)}
        uses={[...new Set(fabrics.flatMap((fabric) => fabric.usos))]}
        filters={filters}
        onChange={onFilters}
      />
      <div className={styles.wall}>
        {matches.map(({ fabric, variant }, position) => (
          <FabricTile
            key={variant.sku}
            fabric={fabric}
            variant={variant}
            large={position % PATTERN_LENGTH === 0}
            onOpen={onOpen}
          />
        ))}
      </div>
    </section>
  );
}
