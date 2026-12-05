import type { Metadata } from "next";
import { Inter } from "next/font/google";

import { ConfigProvider } from "@/config/config-provider";
import { QueryProvider } from "@/query/query-provider";

import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });

export const metadata: Metadata = {
  title: "ROMANTEX",
  description: "Catálogo de telas con asistente conversacional",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="es" className={`dark ${inter.variable}`}>
      <body className="fabric-backdrop min-h-dvh">
        <QueryProvider>
          <ConfigProvider>{children}</ConfigProvider>
        </QueryProvider>
      </body>
    </html>
  );
}
