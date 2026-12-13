import "./globals.css";
import type { ReactNode } from "react";
export const metadata = { title: "MeteoAI", description: "Explora el tiempo y los datos meteorológicos" };
export default function Layout({children}: {children: ReactNode}) {
  return <html lang="es"><body>{children}</body></html>;
}
