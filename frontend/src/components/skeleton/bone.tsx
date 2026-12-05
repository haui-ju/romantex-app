import styles from "./skeleton.module.css";

/** Un bloque que ocupa el sitio de algo que todavía no llegó. */
export function Bone({ className = "" }: Readonly<{ className?: string }>) {
  return <div aria-hidden="true" className={`${styles.bone} ${className}`} />;
}
