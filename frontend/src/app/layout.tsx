import type { Metadata } from "next";
import type { ReactNode } from "react";

import { appOrigin } from "@/lib/config";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "FitCheck | Your wardrobe. Reimagined.",
    template: "%s | FitCheck",
  },
  description:
    "Discover personalized outfits using the clothes you already own.",
  metadataBase: new URL(appOrigin),
  alternates: { canonical: "/" },
  openGraph: {
    title: "FitCheck | Your wardrobe. Reimagined.",
    description:
      "Discover personalized outfits using the clothes you already own.",
    url: "/",
    siteName: "FitCheck",
    type: "website",
  },
  twitter: {
    card: "summary",
    title: "FitCheck | Your wardrobe. Reimagined.",
    description:
      "Discover personalized outfits using the clothes you already own.",
  },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
