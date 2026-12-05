import type { Comparison } from "@/chat";

import styles from "./parts.module.css";

export function ComparisonTable({ columnas, filas }: Readonly<Comparison>) {
  return (
    <div className={styles.table} tabIndex={0} role="region" aria-label="Comparación de telas">
      <table>
        <thead>
          <tr>
            <td />
            {columnas.map((columna) => (
              <th key={columna} scope="col">
                {columna}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {filas.map(({ atributo, valores }) => (
            <tr key={atributo}>
              <th scope="row">{atributo}</th>
              {valores.map((valor, index) => (
                <td key={columnas[index]}>{valor}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
