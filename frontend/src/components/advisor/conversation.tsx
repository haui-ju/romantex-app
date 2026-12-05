import { ArrowDown } from "lucide-react";

import type { Assistant } from "@/chat";
import { Bone } from "@/components/skeleton/bone";

import styles from "./conversation.module.css";
import { Message } from "./message";
import { Thinking } from "./thinking";
import { useFollow } from "./use-follow";
import { Welcome } from "./welcome";

type Props = { assistant: Assistant; onOpenFabric: (sku: string) => void };

export function Conversation({ assistant, onOpenFabric }: Readonly<Props>) {
  const { messages, busy, progress, error, loadingHistory, historyFailed, send } = assistant;
  const { below, jumpToEnd, props } = useFollow([messages, progress, error, loadingHistory], busy);
  const last = messages.at(-1);
  const writing = last?.role === "assistant" && last.parts.some((part) => part.type === "text" && part.text);

  return (
    <div className={styles.frame}>
      <div {...props} className={styles.log} aria-live="polite">
        {loadingHistory && (
          <>
            <Bone className={styles.mineBone} />
            <Bone className={styles.replyBone} />
          </>
        )}
        {historyFailed && <p className={styles.note}>No pude cargar la conversación anterior.</p>}
        {!loadingHistory && !busy && messages.length === 0 && <Welcome onSend={send} />}
        {messages.map((message) => (
          <Message
            key={message.id}
            message={message}
            streaming={busy && message === last}
            disabled={busy}
            onSend={send}
            onOpenFabric={onOpenFabric}
          />
        ))}
        {busy && !writing && <Thinking progress={progress} />}
        {error && (
          <p role="alert" className={styles.error}>
            {error}
          </p>
        )}
      </div>
      {below && (
        <button type="button" className={styles.jump} aria-label="Ir al final" onClick={jumpToEnd}>
          <ArrowDown size={18} strokeWidth={1.8} />
        </button>
      )}
    </div>
  );
}
