import { ArrowRight } from "lucide-react";

import styles from "./ask-panel.module.css";

const EXAMPLES = ["Cortinas que oscurezcan", "Cojines para la terraza", "Algo fácil de limpiar"];

export function AskPanel({ onAsk }: Readonly<{ onAsk: (question: string) => void }>) {
  function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const question = String(new FormData(event.currentTarget).get("question")).trim();
    if (!question) return;
    event.currentTarget.reset();
    onAsk(question);
  }

  return (
    <div className={styles.panel}>
      <form className={styles.form} onSubmit={submit}>
        <label htmlFor="question">¿Qué quieres vestir?</label>
        <input id="question" name="question" placeholder="Un sofá, y tengo dos gatos" autoComplete="off" required />
        <button type="submit" aria-label="Preguntar">
          <ArrowRight size={20} strokeWidth={1.6} />
        </button>
      </form>
      <div className={styles.examples}>
        {EXAMPLES.map((example) => (
          <button key={example} type="button" onClick={() => onAsk(example)}>
            {example}
          </button>
        ))}
      </div>
    </div>
  );
}
