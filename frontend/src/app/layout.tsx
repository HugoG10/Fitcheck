import type { Metadata } from "next";
import type { ReactNode } from "react";

import { appOrigin } from "@/lib/config";
import "./globals.css";

export const metadata: Metadata = {
  title: "FitCheck | Foundation",
  metadataBase: new URL(appOrigin),
  alternates: { canonical: "/" },
  robots: { index: false, follow: false },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
