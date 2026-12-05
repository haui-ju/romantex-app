import styles from "./color-dot.module.css";

/** Círculo de color. Dentro de un botón con `aria-pressed` se marca como elegido. */
export function ColorDot({ background, tone = background }: Readonly<{ background: string; tone?: string }>) {
  return <span aria-hidden="true" className={styles.dot} style={{ background, "--tone": tone } as React.CSSProperties} />;
}
