import styles from "./patch.module.css";

/** Retazo del color de la tela elegida: es la cara del asesor. */
export function Patch({ className = "", children }: Readonly<{ className?: string; children?: React.ReactNode }>) {
  return (
    <span aria-hidden="true" className={`${styles.patch} ${className}`}>
      {children}
    </span>
  );
}
