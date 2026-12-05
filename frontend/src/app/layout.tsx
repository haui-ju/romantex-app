import type { Metadata } from "next";
import { Instrument_Serif, Inter } from "next/font/google";

import { ConfigProvider } from "@/config/config-provider";
import { QueryProvider } from "@/query/query-provider";

import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const display = Instrument_Serif({ subsets: ["latin"], weight: "400", style: ["normal", "italic"], variable: "--font-display" });

export const metadata: Metadata = {
  title: "ROMANTEX",
  description: "Catálogo de telas con asistente conversacional",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="es" className={`dark ${inter.variable} ${display.variable}`}>
      <body>
        <QueryProvider>
          <ConfigProvider>{children}</ConfigProvider>
        </QueryProvider>
      </body>
    </html>
  );
}
