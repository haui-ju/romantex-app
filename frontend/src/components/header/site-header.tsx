"use client";

import { Search } from "lucide-react";
import { useEffect, useState } from "react";

import styles from "./site-header.module.css";

type Props = { search: string; onSearch: (text: string) => void; onSubmit: () => void; onAdvisor: () => void };

export function SiteHeader({ search, onSearch, onSubmit, onAdvisor }: Readonly<Props>) {
  const [stuck, setStuck] = useState(false);

  useEffect(() => {
    const update = () => setStuck(scrollY > 40);
    update();
    addEventListener("scroll", update, { passive: true });
    return () => removeEventListener("scroll", update);
  }, []);

  return (
    <header className={styles.header} data-stuck={stuck}>
      <a className={styles.brand} href="#">
        ROMANTEX
      </a>
      <nav>
        <a href="#catalogo">Catálogo</a>
        <button type="button" onClick={onAdvisor}>
          Asesor
        </button>
      </nav>
      <form
        role="search"
        onSubmit={(event) => {
          event.preventDefault();
          onSubmit();
        }}
      >
        <Search size={18} strokeWidth={1.6} aria-hidden="true" />
        <input
          type="search"
          aria-label="Buscar telas"
          placeholder="Lino, terciopelo, sofá"
          value={search}
          onChange={(event) => onSearch(event.target.value)}
        />
      </form>
    </header>
  );
}
