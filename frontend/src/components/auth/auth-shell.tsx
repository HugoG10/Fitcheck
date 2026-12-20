import type { ReactNode } from "react";

import { SiteFooter } from "@/components/landing/site-footer";
import { SiteHeader } from "@/components/landing/site-header";

export function AuthShell({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <div className="min-h-svh">
      <SiteHeader />
      <main className="mx-auto max-w-md px-6 py-16">
        <h1 className="font-serif text-4xl">{title}</h1>
        {children}
      </main>
      <SiteFooter />
    </div>
  );
}

export function AuthUnavailable() {
  return (
    <p className="mt-6 text-muted-foreground">
      Account access needs a configured Supabase project. Set
      NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY, then reload.
    </p>
  );
}
