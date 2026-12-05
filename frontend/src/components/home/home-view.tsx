"use client";

import { useState } from "react";

import { NO_FILTERS, useProducts } from "@/catalog";
import { Advisor } from "@/components/advisor/advisor";
import { CatalogStatus } from "@/components/catalog-status";
import { CatalogSection } from "@/components/catalog/catalog-section";
import { FabricDetail } from "@/components/detail/fabric-detail";
import { SiteHeader } from "@/components/header/site-header";
import { Hero } from "@/components/hero/hero";
import { HomeSkeleton } from "@/components/skeleton/home-skeleton";

export function HomeView() {
  const { data: fabrics, error, refetch } = useProducts();
  const [filters, setFilters] = useState(NO_FILTERS);
  const [openSku, setOpenSku] = useState<string | null>(null);
  const [advisor, setAdvisor] = useState<{ open: boolean; question: string | null }>({ open: false, question: null });

  // Con datos en pantalla, una actualización fallida no los quita.
  if (!fabrics?.length) {
    if (!fabrics && !error) return <HomeSkeleton />;
    return (
      <div className="h-dvh">
        {error ? (
          <CatalogStatus message={error.message} failed onRetry={() => void refetch()} />
        ) : (
          <CatalogStatus message="Todavía no hay telas a la venta." />
        )}
      </div>
    );
  }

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
