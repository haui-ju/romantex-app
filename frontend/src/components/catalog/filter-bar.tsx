import type { Dispatch, SetStateAction } from "react";

import type { Filters } from "@/catalog";
import { ColorDot } from "@/components/color-dot";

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
        <button type="button" aria-pressed={filters.family === null} onClick={() => onChange((current) => ({ ...current, family: null }))}>
          <ColorDot background={`conic-gradient(${families.map(({ hex }) => hex).join(", ")})`} tone="#6f6a63" />
          todos
        </button>
        {families.map(({ name, hex }) => (
          <button key={name} type="button" aria-pressed={filters.family === name} onClick={() => toggle("family", name)}>
            <ColorDot background={hex} />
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
