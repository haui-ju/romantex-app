"use client";

import { Button } from "@/components/ui/button";
import { useRuntimeConfig } from "@/config/config-provider";

export default function HomePage() {
  const { apiUrl } = useRuntimeConfig();

  return (
    <main className="grid min-h-dvh place-items-center p-6">
      <section className="surface-card flex flex-col items-center gap-4 rounded-xl border p-8 text-center">
        <h1 className="text-3xl font-bold tracking-tight">ROMANTEX</h1>
        <p className="text-muted-foreground">API: {apiUrl}</p>
        <Button asChild size="lg" className="glow-accent">
          <a href={`${apiUrl}/docs`}>Ver documentación de la API</a>
        </Button>
      </section>
    </main>
  );
}
