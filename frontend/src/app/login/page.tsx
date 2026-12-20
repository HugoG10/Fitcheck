import type { Metadata } from "next";
import Link from "next/link";

import { SiteFooter } from "@/components/landing/site-footer";
import { SiteHeader } from "@/components/landing/site-header";
import { Button } from "@/components/ui/button";

export const metadata: Metadata = { title: "Sign in" };

export default function LoginPage() {
  return (
    <div className="min-h-svh">
      <SiteHeader />
      <main className="mx-auto max-w-3xl px-6 py-16">
        <h1 className="font-serif text-4xl">Sign in</h1>
        <p className="mt-6 text-muted-foreground">
          Accounts are not open yet. Join the waitlist and we will write when
          signup is available.
        </p>
        <Button asChild className="mt-8">
          <Link href="/#waitlist">Get early access</Link>
        </Button>
      </main>
      <SiteFooter />
    </div>
  );
}
