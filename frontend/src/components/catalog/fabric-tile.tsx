import { useState } from "react";

import { formatPrice, useImageUrl, type Match } from "@/catalog";
import { ColorSwatches } from "@/components/color-swatches";

import styles from "./fabric-tile.module.css";
import { useReveal } from "./use-reveal";

type Props = Match & { large: boolean; onOpen: (sku: string) => void };

export function FabricTile({ fabric, variant, large, onOpen }: Readonly<Props>) {
  const [sku, setSku] = useState(variant.sku);
  // El color elegido puede dejar de venderse tras una actualización.
  const shown = fabric.variantes.find((item) => item.sku === sku) ?? variant;
  const imageUrl = useImageUrl();
  const { ref, revealed } = useReveal();

  return (
    <article ref={ref} className={styles.tile} data-revealed={revealed} style={{ background: shown.hex }}>
      <img
        src={imageUrl(large ? shown.imagen_url : shown.imagen_miniatura_url)}
        alt={`${fabric.nombre} ${shown.color}`}
        loading="lazy"
      />
      {fabric.apto_mascotas && <span className={styles.badge}>Apta para mascotas</span>}
      <div className={styles.info}>
        <button type="button" className={styles.open} onClick={() => onOpen(shown.sku)}>
          <small>{fabric.tipo_tejido}</small>
          <h3>{fabric.nombre}</h3>
        </button>
        <div className={styles.row}>
          <span>
            <b>{formatPrice(shown.precio_metro)}</b> / metro
          </span>
          <span>{shown.color}</span>
        </div>
        <ColorSwatches className={styles.colors} size="small" colors={fabric.variantes} selected={sku} onSelect={setSku} />
      </div>
    </article>
  );
}
