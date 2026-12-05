import { formatNumber, formatPrice, useImageUrl, type Product } from "@/catalog";
import { ColorSwatches } from "@/components/color-swatches";
import { DialogTitle } from "@/components/ui/dialog";

import styles from "./fabric-detail.module.css";

const SECTIONS = {
  descripcion: "Descripción",
  usos: "Usos",
  especificaciones: "Especificaciones",
  cuidado: "Cuidado",
} as const;

type Props = { product: Product; onSku: (sku: string) => void; onAsk: (question: string) => void };

export function FabricSheet({ product, onSku, onAsk }: Readonly<Props>) {
  const { tela, variante, otros_colores, ficha } = product;
  const imageUrl = useImageUrl();
  // Orden fijo para que los colores no salten al cambiar el elegido.
  const colors = [variante, ...otros_colores].sort((a, b) => a.sku.localeCompare(b.sku));
  const specs = [
    ["Resistencia Martindale", tela.martindale_ciclos && `${formatNumber(tela.martindale_ciclos)} ciclos`],
    ["Gramaje", `${tela.gramaje_gm2} g/m²`],
    ["Solidez a la luz", tela.solidez_luz && `${tela.solidez_luz} de 8`],
    ["Ancho", `${tela.ancho_cm} cm`],
    ["Composición", tela.fibras],
  ].filter(([, value]) => value);
  const extras = [
    tela.apto_mascotas && "apta para mascotas",
    tela.antimanchas && "antimanchas",
    tela.repelente_agua && "repele el agua",
    tela.apto_exterior && "apta para exterior",
  ].filter(Boolean);

  return (
    <div className={styles.body} style={{ "--fabric": variante.hex } as React.CSSProperties}>
      <figure className={styles.photo}>
        <img key={variante.sku} src={imageUrl(variante.imagen_url)} alt={`${tela.nombre} ${variante.color}`} />
        <figcaption>
          Foto:{" "}
          <a href={variante.credito.fuente_url} target="_blank" rel="noreferrer">
            {variante.credito.autor}
          </a>
          , {variante.credito.licencia}
        </figcaption>
      </figure>
      <div className={styles.sheet}>
        <p className={styles.muted}>
          {tela.tipo_tejido}, código {variante.sku}
        </p>
        <DialogTitle className={styles.title}>
          {tela.nombre} <em>{variante.color}</em>
        </DialogTitle>
        <p className={styles.lead}>{tela.descripcion_corta}.</p>
        <p className={styles.price}>
          {formatPrice(variante.precio_metro)} <span>por metro, {formatNumber(variante.stock_metros)} m disponibles</span>
        </p>
        <ColorSwatches className={styles.colors} colors={colors} selected={variante.sku} onSelect={onSku} />
        <dl className={styles.specs}>
          {specs.map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
        <p className={styles.muted}>
          Para {tela.usos.join(", ")}
          {extras.length > 0 && `. Además: ${extras.join(", ")}`}.{tela.lavado && ` ${tela.lavado}.`}
        </p>
        <button type="button" className={styles.ask} onClick={() => onAsk(`Quiero saber más de ${tela.nombre} ${variante.color}`)}>
          Preguntar por esta tela
        </button>
        {ficha.map(({ seccion, texto }) => (
          <section key={seccion} className={styles.section}>
            <h3>{SECTIONS[seccion]}</h3>
            <p>{texto}</p>
          </section>
        ))}
      </div>
    </div>
  );
}
