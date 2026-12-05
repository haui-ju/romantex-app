import { ColorDot } from "./color-dot";
import styles from "./color-swatches.module.css";

type Swatch = { sku: string; color: string; hex: string };

type Props = {
  colors: Swatch[];
  selected: string;
  onSelect: (sku: string) => void;
  size?: "small" | "large";
  className?: string;
};

export function ColorSwatches({ colors, selected, onSelect, size = "large", className = "" }: Readonly<Props>) {
  return (
    <div role="group" aria-label="Colores" className={`${styles.list} ${styles[size]} ${className}`}>
      {colors.map(({ sku, color, hex }) => (
        <button
          key={sku}
          type="button"
          title={color}
          aria-label={`Color ${color}`}
          aria-pressed={sku === selected}
          onClick={() => onSelect(sku)}
        >
          <ColorDot background={hex} />
        </button>
      ))}
    </div>
  );
}
