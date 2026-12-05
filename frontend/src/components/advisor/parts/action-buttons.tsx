import { ArrowRight, ArrowUpRight, Eye } from "lucide-react";

import { visibleButtons, type AssistantPart, type VisibleButton } from "@/chat";

import styles from "./parts.module.css";

type Props = {
  buttons: Extract<AssistantPart, { type: "data-actions" }>["data"]["botones"];
  disabled: boolean;
  onSend: (text: string) => void;
  onOpen: (sku: string) => void;
};

export function ActionButtons({ buttons, disabled, onSend, onOpen }: Readonly<Props>) {
  const visible = visibleButtons(buttons);
  const details = visible.filter((button) => button.kind === "detail");
  const replies = visible.filter((button) => button.kind !== "detail");

  function reply(button: Exclude<VisibleButton, { kind: "detail" }>) {
    if (button.kind === "link") {
      return (
        <a key={button.label} href={button.url} target="_blank" rel="noreferrer">
          {button.label}
          <ArrowUpRight size={16} strokeWidth={1.8} aria-hidden="true" />
        </a>
      );
    }
    return (
      <button key={button.label} type="button" disabled={disabled} onClick={() => onSend(button.prompt)}>
        {button.label}
        <ArrowRight size={16} strokeWidth={1.8} aria-hidden="true" />
      </button>
    );
  }

  return (
    <>
      {details.length > 0 && (
        <div className={styles.details}>
          {details.map((button) => (
            <button key={button.label} type="button" onClick={() => onOpen(button.sku)}>
              <Eye size={18} strokeWidth={1.6} aria-hidden="true" />
              <span>{button.label}</span>
              <ArrowRight size={16} strokeWidth={1.8} aria-hidden="true" />
            </button>
          ))}
        </div>
      )}
      {replies.length > 0 && <div className={styles.replies}>{replies.map(reply)}</div>}
    </>
  );
}
