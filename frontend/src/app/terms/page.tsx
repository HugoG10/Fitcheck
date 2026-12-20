import type { Metadata } from "next";

import { SiteFooter } from "@/components/landing/site-footer";
import { SiteHeader } from "@/components/landing/site-header";

export const metadata: Metadata = { title: "Terms" };

export default function TermsPage() {
  return (
    <div className="min-h-svh">
      <SiteHeader />
      <main className="mx-auto max-w-3xl px-6 py-16">
        <h1 className="font-serif text-4xl">Terms</h1>
        <p className="mt-6 text-muted-foreground">
          Final terms are not published yet. Joining the waitlist does not create
          a paid subscription. An account can be deleted from Settings.
        </p>
      </main>
      <SiteFooter />
    </div>
  );
}
