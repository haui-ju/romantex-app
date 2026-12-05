import { ArrowUpRight } from "lucide-react";

import { formatPrice, useImageUrl } from "@/catalog";
import type { Product } from "@/chat";

import styles from "./parts.module.css";

export function ProductCards({ items, onOpen }: Readonly<{ items: Product[]; onOpen: (sku: string) => void }>) {
  const imageUrl = useImageUrl();

  return (
    <div className={styles.cards}>
      {items.map((item) => (
        <button key={item.sku} type="button" onClick={() => onOpen(item.sku)}>
          <img src={imageUrl(item.imagen_url)} alt="" loading="lazy" />
          <ArrowUpRight className={styles.open} size={18} strokeWidth={1.8} aria-hidden="true" />
          <span>
            <small>{item.color}</small>
            <b>{item.nombre}</b>
            <em>
              {formatPrice(item.precio_metro)} <small>por metro</small>
            </em>
          </span>
        </button>
      ))}
    </div>
  );
}
