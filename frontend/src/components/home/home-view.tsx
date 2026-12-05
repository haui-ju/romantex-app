"use client";

import { useState } from "react";

import { useProducts, type Filters } from "@/catalog";
import { Advisor } from "@/components/advisor/advisor";
import { CatalogSection } from "@/components/catalog/catalog-section";
import { FabricDetail } from "@/components/detail/fabric-detail";
import { SiteHeader } from "@/components/header/site-header";
import { Hero } from "@/components/hero/hero";

const NO_FILTERS: Filters = { text: "", family: null, use: null };

export function HomeView() {
  const { data: fabrics, isError } = useProducts();
  const [filters, setFilters] = useState(NO_FILTERS);
  const [openSku, setOpenSku] = useState<string | null>(null);
  const [advisor, setAdvisor] = useState<{ open: boolean; question: string | null }>({ open: false, question: null });

  if (isError) {
    return (
      <p role="alert" className="text-destructive p-8 text-center">
        El catálogo no está disponible por ahora.
      </p>
    );
  }
  if (!fabrics) return <p className="text-muted-foreground p-8 text-center">Cargando…</p>;

  function ask(question: string) {
    setOpenSku(null);
    setAdvisor({ open: true, question });
  }

  const setAdvisorOpen = (open: boolean) => setAdvisor((current) => ({ ...current, open }));

  return (
    <>
      <SiteHeader
        search={filters.text}
        onSearch={(text) => setFilters((current) => ({ ...current, text }))}
        onSubmit={() => document.getElementById("catalogo")?.scrollIntoView()}
        onAdvisor={() => setAdvisorOpen(true)}
      />
      <main>
        <Hero fabrics={fabrics} onAsk={ask} onOpen={setOpenSku} />
        <CatalogSection fabrics={fabrics} filters={filters} onFilters={setFilters} onOpen={setOpenSku} />
      </main>
      <footer className="text-muted-foreground border-t px-[4vw] pt-10 pb-28 text-xs">
        Catálogo de demostración: no son datos oficiales de ROMANTEX. Fotos con licencia Creative Commons; el crédito
        está en cada tela.
      </footer>
      <FabricDetail sku={openSku} onSku={setOpenSku} onClose={() => setOpenSku(null)} onAsk={ask} />
      <Advisor
        fabrics={fabrics}
        {...advisor}
        onOpenChange={setAdvisorOpen}
        onAsk={ask}
        onOpenFabric={setOpenSku}
      />
    </>
  );
}
