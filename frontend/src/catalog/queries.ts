import { keepPreviousData, useQuery } from "@tanstack/react-query";

import { useRuntimeConfig } from "@/config/config-provider";

import { resolveImageUrl } from "./images";
import { inShowcaseOrder } from "./showcase";
import { getProduct, getProducts } from "./source";

export const useProducts = () => useQuery({ queryKey: ["products"], queryFn: getProducts, select: inShowcaseOrder });

export const useProduct = (sku: string) =>
  // Conserva la ficha anterior mientras llega la del color nuevo.
  useQuery({ queryKey: ["products", sku], queryFn: () => getProduct(sku), placeholderData: keepPreviousData });

export function useImageUrl(): (path: string) => string {
  const { imagesUrl } = useRuntimeConfig();
  return (path) => resolveImageUrl(path, imagesUrl);
}
