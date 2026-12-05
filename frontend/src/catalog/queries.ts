import { keepPreviousData, useQuery } from "@tanstack/react-query";

import { useRuntimeConfig } from "@/config/config-provider";

import { resolveImageUrl } from "./images";
import { inShowcaseOrder } from "./showcase";
import { CatalogError, getProduct, getProducts } from "./source";

const FRESH_FOR_MS = 60_000;

// Un reintento cubre un fallo pasajero. No se repite lo que no va a cambiar (404) ni una espera ya agotada.
const retry = (failures: number, error: Error) => failures < 1 && error instanceof CatalogError && error.retriable;

export function useProducts() {
  const { apiUrl } = useRuntimeConfig();
  return useQuery({
    queryKey: ["products", apiUrl],
    queryFn: ({ signal }) => getProducts(apiUrl, signal),
    select: inShowcaseOrder,
    staleTime: FRESH_FOR_MS,
    retry,
  });
}

export function useProduct(sku: string) {
  const { apiUrl } = useRuntimeConfig();
  return useQuery({
    queryKey: ["product", apiUrl, sku],
    queryFn: ({ signal }) => getProduct(apiUrl, sku, signal),
    // Conserva la ficha anterior mientras llega la del color nuevo.
    placeholderData: keepPreviousData,
    staleTime: FRESH_FOR_MS,
    retry,
  });
}

export function useImageUrl(): (path: string) => string {
  const { imagesUrl } = useRuntimeConfig();
  return (path) => resolveImageUrl(path, imagesUrl);
}
