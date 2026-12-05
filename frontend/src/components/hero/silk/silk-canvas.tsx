"use client";

import { useEffect, useRef } from "react";

import { createSilk } from "./renderer";

export function SilkCanvas({ color, className }: Readonly<{ color: string; className?: string }>) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const silk = useRef<ReturnType<typeof createSilk>>(null);
  const initialColor = useRef(color);

  useEffect(() => {
    silk.current = createSilk(canvas.current!, initialColor.current);
    return () => silk.current?.destroy();
  }, []);

  useEffect(() => silk.current?.setColor(color), [color]);

  // El degradado de la clase es lo que se ve si no hay WebGL.
  return <canvas ref={canvas} aria-hidden="true" className={className} />;
}
