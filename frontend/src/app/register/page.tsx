import type { Metadata } from "next";
import Link from "next/link";

import { SiteFooter } from "@/components/landing/site-footer";
import { SiteHeader } from "@/components/landing/site-header";
import { Button } from "@/components/ui/button";

export const metadata: Metadata = { title: "Get started" };

export default function RegisterPage() {
  return (
    <div className="min-h-svh">
      <SiteHeader />
      <main className="mx-auto max-w-3xl px-6 py-16">
        <h1 className="font-serif text-4xl">Get started</h1>
        <p className="mt-6 text-muted-foreground">
          FitCheck is collecting a waitlist. Account registration starts later.
        </p>
        <Button asChild className="mt-8">
          <Link href="/#waitlist">Join the waitlist</Link>
        </Button>
      </main>
      <SiteFooter />
    </div>
  );
}
