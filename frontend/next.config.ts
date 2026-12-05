import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "export",
  // La optimización de imágenes de Next necesita un servidor; el sitio solo son archivos en S3.
  images: { unoptimized: true },
  // Next 16.5 escribe archivos para agentes (AGENTS.md) en el proyecto al arrancar.
  agentRules: false,
  experimental: { agentUpgrade: false },
};

export default nextConfig;
