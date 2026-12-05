"use client";

import { useQuery } from "@tanstack/react-query";
import { createContext, useContext } from "react";

import { loadRuntimeConfig } from "./load-config";
import type { RuntimeConfig } from "./schema";

const ConfigContext = createContext<RuntimeConfig | null>(null);

export function ConfigProvider({ children }: Readonly<{ children: React.ReactNode }>) {
  const { data, isError } = useQuery({
    queryKey: ["runtime-config"],
    queryFn: loadRuntimeConfig,
    staleTime: Infinity,
    retry: 1,
  });

  if (isError) {
    return (
      <p role="alert" className="text-destructive p-8 text-center">
        No se pudo cargar la configuración del sitio. Vuelve a intentarlo en unos minutos.
      </p>
    );
  }
  if (!data) return <p className="text-muted-foreground p-8 text-center">Cargando…</p>;

  return <ConfigContext value={data}>{children}</ConfigContext>;
}

export function useRuntimeConfig(): RuntimeConfig {
  const config = useContext(ConfigContext);
  if (!config) throw new Error("useRuntimeConfig necesita estar dentro de ConfigProvider");
  return config;
}
