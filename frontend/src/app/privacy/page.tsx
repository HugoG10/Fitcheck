import type { Metadata } from "next";

import { SiteFooter } from "@/components/landing/site-footer";
import { SiteHeader } from "@/components/landing/site-header";

export const metadata: Metadata = { title: "Privacy" };

export default function PrivacyPage() {
  return (
    <div className="min-h-svh">
      <SiteHeader />
      <main className="mx-auto max-w-3xl px-6 py-16">
        <h1 className="font-serif text-4xl">Privacy</h1>
        <p className="mt-6 text-muted-foreground">
          Final privacy copy is not published yet. The waitlist stores an email
          address, a consent time, and optional campaign parameters. An account
          stores the email used to sign in, profile details, and style
          preferences. Wardrobe photos are not collected until that feature
          ships.
        </p>
      </main>
      <SiteFooter />
    </div>
  );
}
