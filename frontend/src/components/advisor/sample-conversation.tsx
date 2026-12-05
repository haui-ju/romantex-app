// Conversación fija mientras el asistente no está conectado.
import { coverVariant, formatPrice, useImageUrl, type Fabric } from "@/catalog";

import styles from "./advisor.module.css";

type Props = { fabrics: Fabric[]; question: string | null; onOpenFabric: (sku: string) => void };

export function SampleConversation({ fabrics, question, onOpenFabric }: Readonly<Props>) {
  const imageUrl = useImageUrl();
  const picks = fabrics
    .filter((fabric) => fabric.apto_mascotas)
    .slice(0, 2)
    .map((fabric, position) => ({ fabric, variant: coverVariant(fabric, position + 1) }));

  if (!question) {
    return (
      <div className={styles.log}>
        <p>Hola. Cuéntame qué quieres vestir.</p>
      </div>
    );
  }

  return (
    <div className={styles.log} aria-live="polite">
      <p className={styles.mine}>{question}</p>
      <p className={styles.note}>Respuesta de ejemplo: el asistente todavía no está conectado.</p>
      <p>Estas dos son aptas para mascotas.</p>
      <div className={styles.cards}>
        {picks.map(({ fabric, variant }) => (
          <button key={variant.sku} type="button" onClick={() => onOpenFabric(variant.sku)}>
            <img src={imageUrl(variant.imagen_miniatura_url)} alt="" />
            <b>{fabric.nombre}</b>
            <small>
              {variant.color}, {formatPrice(variant.precio_metro)}
            </small>
          </button>
        ))}
      </div>
    </div>
  );
}
