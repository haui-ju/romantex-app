import { ArrowUpRight, MessageCircle } from "lucide-react";

import { isWebUrl } from "@/chat";

import styles from "./parts.module.css";

export function ContactButton({ etiqueta, url }: Readonly<{ etiqueta: string; url: string }>) {
  if (!isWebUrl(url)) return null;
  return (
    <a className={styles.contact} href={url} target="_blank" rel="noreferrer">
      <MessageCircle size={22} strokeWidth={1.8} aria-hidden="true" />
      <span>
        <b>{etiqueta}</b>
        <small>Se abre WhatsApp con tu mensaje listo</small>
      </span>
      <ArrowUpRight size={18} strokeWidth={1.8} aria-hidden="true" />
    </a>
  );
}
