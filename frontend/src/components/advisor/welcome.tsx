import { ArrowUpRight } from "lucide-react";

import styles from "./conversation.module.css";

const IDEAS = ["¿Qué telas rojas tienen?", "Tela para sofá, tengo gatos", "Quiero hablar con un asesor"];

export function Welcome({ onSend }: Readonly<{ onSend: (text: string) => void }>) {
  return (
    <div className={styles.welcome}>
      <h2>¿Qué quieres vestir?</h2>
      <p>Cuéntame el mueble, el color o quién vive en casa y te muestro telas del catálogo.</p>
      {IDEAS.map((idea) => (
        <button key={idea} type="button" onClick={() => onSend(idea)}>
          {idea}
          <ArrowUpRight size={18} strokeWidth={1.6} aria-hidden="true" />
        </button>
      ))}
    </div>
  );
}
