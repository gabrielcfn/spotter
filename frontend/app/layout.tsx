import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Spotter — Sua semana de treinos",
  description: "Organize sua semana de treinos. Demonstração local do Spotter.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="pt-BR">
      <body>{children}</body>
    </html>
  );
}
