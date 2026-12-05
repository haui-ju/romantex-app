import { Bone } from "@/components/skeleton/bone";

import styles from "./conversation.module.css";
import { Patch } from "./patch";

/** Mientras no hay texto: lo que informa el agente y un hueco con forma de respuesta. */
export function Thinking({ progress }: Readonly<{ progress: string | null }>) {
  return (
    <div className={styles.thinking}>
      <p>
        <Patch className={styles.working} />
        {progress && (
          <span key={progress} className={styles.progress}>
            {progress}
          </span>
        )}
      </p>
      <Bone className={styles.lineLong} />
      <Bone className={styles.lineShort} />
    </div>
  );
}
