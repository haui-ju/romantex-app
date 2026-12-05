import styles from "./catalog-status.module.css";

type Props = { message: string; failed?: boolean; onRetry?: () => void };

/** Lo que se ve en lugar del catálogo o de una ficha: vacío o con error. */
export function CatalogStatus({ message, failed = false, onRetry }: Readonly<Props>) {
  return (
    <div className={styles.status} role={failed ? "alert" : "status"}>
      <p className={styles.brand}>ROMANTEX</p>
      <p>{message}</p>
      {onRetry && (
        <button type="button" onClick={onRetry}>
          Reintentar
        </button>
      )}
    </div>
  );
}
