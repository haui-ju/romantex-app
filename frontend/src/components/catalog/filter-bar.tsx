import type { Dispatch, SetStateAction } from "react";

import type { Filters } from "@/catalog";

import styles from "./filter-bar.module.css";

type Props = {
  families: { name: string; hex: string }[];
  uses: string[];
  filters: Filters;
  onChange: Dispatch<SetStateAction<Filters>>;
};

export function FilterBar({ families, uses, filters, onChange }: Readonly<Props>) {
  // Pulsar el filtro activo lo quita.
  const toggle = (key: "family" | "use", value: string) =>
    onChange((current) => ({ ...current, [key]: current[key] === value ? null : value }));

  return (
    <div className={styles.bar}>
      <div role="group" aria-label="Color" className={styles.families}>
        {families.map(({ name, hex }) => (
          <button key={name} type="button" aria-pressed={filters.family === name} onClick={() => toggle("family", name)}>
            <i style={{ background: hex }} />
            {name}
          </button>
        ))}
      </div>
      <div role="group" aria-label="Uso" className={styles.uses}>
        {uses.map((use) => (
          <button key={use} type="button" aria-pressed={filters.use === use} onClick={() => toggle("use", use)}>
            {use}
          </button>
        ))}
      </div>
    </div>
  );
}
