// Reutiliza las clases de la cabecera y la portada para ocupar las mismas medidas y que nada salte.
import header from "@/components/header/site-header.module.css";
import sample from "@/components/hero/fabric-sample.module.css";
import hero from "@/components/hero/hero.module.css";

import { Bone } from "./bone";
import styles from "./skeleton.module.css";

export function HomeSkeleton() {
  return (
    <div aria-busy="true" aria-label="Cargando el catálogo">
      <header className={header.header}>
        <span className={header.brand}>ROMANTEX</span>
        <Bone className={styles.search} />
      </header>
      <section className={hero.hero}>
        <div className={hero.copy}>
          <Bone className={styles.headline} />
          <Bone className={`${styles.headline} ${styles.short}`} />
          <Bone className={styles.lead} />
          <Bone className={styles.composer} />
        </div>
        <div className={hero.showcase}>
          <div className={sample.specimen}>
            <div className={sample.featured}>
              {Array.from({ length: 4 }, (_, index) => (
                <Bone key={index} className={styles.thumb} />
              ))}
            </div>
            <div className={sample.stage}>
              <Bone className={styles.cloth} />
              <Bone className={styles.palette} />
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
