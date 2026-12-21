import type { ReactNode } from "react";
import Link from "next/link";

import { SiteFooter } from "@/components/landing/site-footer";
import { SiteHeader } from "@/components/landing/site-header";

export function AuthShell({
  title,
  description,
  children,
}: {
  title: string;
  description?: string;
  children: ReactNode;
}) {
  return (
    <div className="min-h-svh">
      <SiteHeader />
      <main className="mx-auto grid max-w-6xl gap-8 px-6 py-12 sm:px-10 lg:grid-cols-[0.9fr_1.1fr] lg:items-start lg:py-20">
        <section className="hero-enter max-w-md">
          <p className="text-xs font-medium tracking-[0.2em] uppercase">
            FitCheck account
          </p>
          <h1 className="mt-4 font-serif text-4xl tracking-[-0.04em] sm:text-5xl">
            {title}
          </h1>
          <p className="mt-4 text-muted-foreground">
            {description ??
              "Sign in to open your wardrobe, lookbook, and account details."}
          </p>
          <ul className="mt-8 grid gap-3 text-sm text-muted-foreground">
            <li className="rounded-xl border border-border bg-card px-4 py-3">
              Private wardrobe photos stay on your account.
            </li>
            <li className="rounded-xl border border-border bg-card px-4 py-3">
              After you sign in, your account shows email, profile, and preferences.
            </li>
            <li className="rounded-xl border border-border bg-card px-4 py-3">
              You can export or delete the account whenever you want.
            </li>
          </ul>
          <p className="mt-6 text-sm text-muted-foreground">
            Questions first?{" "}
            <Link href="/#faq" className="text-foreground underline-offset-4 hover:underline">
              Read the FAQ
            </Link>
            .
          </p>
        </section>
        <section className="hero-enter-late rounded-2xl border border-border bg-card p-6 shadow-[0_24px_60px_rgb(23_23_23_/_0.05)] sm:p-8">
          {children}
        </section>
      </main>
      <SiteFooter />
    </div>
  );
}

export function AuthUnavailable() {
  return (
    <p className="text-muted-foreground">
      Account access needs a configured Supabase project. Set
      NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY, then reload.
    </p>
  );
}
