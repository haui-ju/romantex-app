"use client";

import { X } from "lucide-react";
import { useRef } from "react";

import { useProduct } from "@/catalog";
import { Dialog, DialogClose, DialogContent } from "@/components/ui/dialog";

import styles from "./fabric-detail.module.css";
import { FabricSheet } from "./fabric-sheet";

type Props = {
  sku: string | null;
  onSku: (sku: string) => void;
  onClose: () => void;
  onAsk: (question: string) => void;
};

export function FabricDetail({ sku, onSku, onClose, onAsk }: Readonly<Props>) {
  const close = useRef<HTMLButtonElement>(null);
  // Al preguntar, el foco lo toma el asesor: no debe volver a la tela.
  const handedOver = useRef(false);

  function ask(question: string) {
    handedOver.current = true;
    onAsk(question);
  }

  return (
    <Dialog open={sku !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent
        aria-describedby={undefined}
        className={styles.dialog}
        onOpenAutoFocus={(event) => {
          event.preventDefault();
          handedOver.current = false;
          close.current?.focus();
        }}
        onCloseAutoFocus={(event) => handedOver.current && event.preventDefault()}
      >
        {sku && <DetailBody sku={sku} onSku={onSku} onAsk={ask} />}
        <DialogClose ref={close} className={styles.close} aria-label="Cerrar">
          <X size={20} strokeWidth={1.6} />
        </DialogClose>
      </DialogContent>
    </Dialog>
  );
}

function DetailBody({ sku, onSku, onAsk }: Readonly<{ sku: string } & Pick<Props, "onSku" | "onAsk">>) {
  const { data, isError } = useProduct(sku);

  if (data) return <FabricSheet product={data} onSku={onSku} onAsk={onAsk} />;
  return <p className={styles.message}>{isError ? "No se pudo abrir esta tela." : "Cargando…"}</p>;
}
