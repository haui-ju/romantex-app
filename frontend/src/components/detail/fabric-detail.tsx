"use client";

import { X } from "lucide-react";
import { useRef } from "react";

import { CatalogError, useProduct } from "@/catalog";
import { CatalogStatus } from "@/components/catalog-status";
import { SheetSkeleton } from "@/components/skeleton/sheet-skeleton";
import { Dialog, DialogClose, DialogContent, DialogTitle } from "@/components/ui/dialog";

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
  // El diálogo se abre sin disparador propio, así que el foco se devuelve a mano a quien lo tenía.
  const opener = useRef<HTMLElement | null>(null);

  function ask(question: string) {
    // El foco lo toma el asesor.
    opener.current = null;
    onAsk(question);
  }

  return (
    <Dialog open={sku !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent
        aria-describedby={undefined}
        className={styles.dialog}
        onOpenAutoFocus={(event) => {
          event.preventDefault();
          opener.current = document.activeElement as HTMLElement;
          close.current?.focus();
        }}
        onCloseAutoFocus={(event) => {
          event.preventDefault();
          opener.current?.focus({ preventScroll: true });
        }}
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
  const { data, error, refetch } = useProduct(sku);

  if (data) return <FabricSheet product={data} onSku={onSku} onAsk={onAsk} />;
  const gone = error instanceof CatalogError && error.status === 404;
  return (
    <>
      <DialogTitle className="sr-only">Ficha de tela</DialogTitle>
      {error ? (
        <CatalogStatus message={error.message} failed onRetry={gone ? undefined : () => void refetch()} />
      ) : (
        <SheetSkeleton />
      )}
    </>
  );
}
