"use client";

import { ArrowDown } from "lucide-react";
import { useState } from "react";

import { coverVariant, featuredFabrics, type Fabric } from "@/catalog";
import { useAmbient } from "@/components/ambient/use-ambient";

import { AskPanel } from "./ask-panel";
import { FabricSample } from "./fabric-sample";
import styles from "./hero.module.css";
import { SilkCanvas } from "./silk/silk-canvas";

type Props = { fabrics: Fabric[]; onAsk: (question: string) => void; onOpen: (sku: string) => void };

export function Hero({ fabrics, onAsk, onOpen }: Readonly<Props>) {
  const featured = featuredFabrics(fabrics);
  const [chosen, setChosen] = useState({ code: "", sku: "" });
  // Se guardan códigos y no objetos: si una actualización retira lo elegido, se muestra otro disponible.
  const fabric = fabrics.find((item) => item.codigo === chosen.code) ?? featured[0]!;
  const variant = fabric.variantes.find((item) => item.sku === chosen.sku) ?? coverVariant(fabric, 0);
  const colors = fabrics.reduce((total, fabric) => total + fabric.variantes.length, 0);
  useAmbient(variant.hex);

  return (
    <section className={styles.hero}>
      <SilkCanvas color={variant.hex} className={styles.silk} />
      <div className={styles.copy}>
        <h1>
          {fabrics.length} telas.
          <br />
          <span>{colors} colores.</span>
        </h1>
        <p>Para sofás, cortinas, cojines y exterior. Cuenta lo que necesitas y el asistente te muestra opciones del catálogo.</p>
        <AskPanel onAsk={onAsk} />
        <a href="#catalogo">
          Ver todo el catálogo
          <ArrowDown size={18} strokeWidth={1.6} />
        </a>
      </div>
      <div className={styles.showcase}>
        <FabricSample
          featured={featured}
          fabric={fabric}
          variant={variant}
          onSelect={({ codigo }, sku) => setChosen({ code: codigo, sku })}
          onOpen={onOpen}
        />
      </div>
    </section>
  );
}
