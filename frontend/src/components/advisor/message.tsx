import type { UIMessage } from "ai";
import { Streamdown } from "streamdown";

import { parsePart, type AssistantPart } from "@/chat";

import styles from "./conversation.module.css";
import { ActionButtons } from "./parts/action-buttons";
import { ComparisonTable } from "./parts/comparison-table";
import { ContactButton } from "./parts/contact-button";
import { ProductCards } from "./parts/product-cards";
import { Patch } from "./patch";

type Props = {
  message: UIMessage;
  streaming: boolean;
  disabled: boolean;
  onSend: (text: string) => void;
  onOpenFabric: (sku: string) => void;
};

export function Message({ message, ...context }: Readonly<Props>) {
  const parts = message.parts.flatMap((part) => parsePart(part) ?? []);

  if (message.role === "user") {
    return (
      <p data-question className={styles.mine}>
        {parts.map((part) => (part.type === "text" ? part.text : ""))}
      </p>
    );
  }
  if (parts.length === 0) return null;
  return (
    <div className={styles.reply}>
      <p className={styles.author}>
        <Patch />
        Asesor
      </p>
      {parts.map((part, index) => (
        <Part key={index} part={part} {...context} />
      ))}
    </div>
  );
}

function Part({ part, streaming, disabled, onSend, onOpenFabric }: Readonly<{ part: AssistantPart } & Omit<Props, "message">>) {
  switch (part.type) {
    case "text":
      return (
        // Las fotos solo llegan en las tarjetas, con datos de la base: el texto no carga imágenes.
        <Streamdown className={styles.text} isAnimating={streaming} disallowedElements={["img"]}>
          {part.text}
        </Streamdown>
      );
    case "data-product_cards":
      return <ProductCards items={part.data.items} onOpen={onOpenFabric} />;
    case "data-comparison_table":
      return <ComparisonTable {...part.data} />;
    case "data-actions":
      return <ActionButtons buttons={part.data.botones} disabled={disabled} onSend={onSend} onOpen={onOpenFabric} />;
    case "data-contact":
      return <ContactButton {...part.data} />;
  }
}
