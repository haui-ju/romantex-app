import { coverVariant, formatPrice, useImageUrl, type Fabric, type Variant } from "@/catalog";
import { ColorSwatches } from "@/components/color-swatches";

import styles from "./fabric-sample.module.css";

type Props = {
  featured: Fabric[];
  fabric: Fabric;
  variant: Variant;
  onSelect: (fabric: Fabric, sku: string) => void;
  onOpen: (sku: string) => void;
};

const TILT_LIMIT = 8;

function tilt(event: React.PointerEvent<HTMLDivElement>) {
  const box = event.currentTarget.getBoundingClientRect();
  const clamp = (degrees: number) => `${Math.max(-TILT_LIMIT, Math.min(TILT_LIMIT, degrees))}deg`;
  event.currentTarget.style.setProperty("--tilt-y", clamp((event.clientX - box.left - box.width / 2) / 40));
  event.currentTarget.style.setProperty("--tilt-x", clamp((box.top + box.height / 2 - event.clientY) / 40));
}

export function FabricSample({ featured, fabric, variant, onSelect, onOpen }: Readonly<Props>) {
  const imageUrl = useImageUrl();

  return (
    <div className={styles.specimen}>
      <div role="group" aria-label="Telas destacadas" className={styles.featured}>
        {featured.map((item, position) => (
          <button
            key={item.codigo}
            type="button"
            aria-label={item.nombre}
            aria-pressed={item.codigo === fabric.codigo}
            onClick={() => onSelect(item, coverVariant(item, position).sku)}
          >
            <img src={imageUrl(coverVariant(item, position).imagen_miniatura_url)} alt="" />
          </button>
        ))}
      </div>
      <div className={styles.stage}>
        <div className={styles.sample} onPointerMove={tilt} onPointerLeave={(event) => event.currentTarget.removeAttribute("style")}>
          <button type="button" className={styles.cloth} onClick={() => onOpen(variant.sku)}>
            {/* La clave reinicia la animación de desenrollado con cada color. */}
            <img key={variant.sku} src={imageUrl(variant.imagen_url)} alt={`${fabric.nombre} ${variant.color}: ver ficha`} />
          </button>
          <div className={styles.tag}>
            <small>{fabric.tipo_tejido}</small>
            <b>{fabric.nombre}</b>
            <p>
              {formatPrice(variant.precio_metro)} <span>por metro</span>
            </p>
          </div>
        </div>
        <p className={styles.chosen} aria-live="polite">
          {variant.color} <span>de {fabric.variantes.length} colores</span>
        </p>
        <ColorSwatches
          className={styles.palette}
          colors={fabric.variantes}
          selected={variant.sku}
          onSelect={(sku) => onSelect(fabric, sku)}
        />
      </div>
    </div>
  );
}
