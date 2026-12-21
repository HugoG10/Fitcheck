import type { ReactNode } from "react";
import Link from "next/link";

import { AppNav } from "@/components/app/app-nav";
import { requireUser } from "@/lib/session";

export default async function AppLayout({ children }: { children: ReactNode }) {
  await requireUser();
  return (
    <div className="min-h-svh pb-20 md:pb-0">
      <header className="sticky top-0 z-30 border-b border-border/80 bg-background/85 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-6 py-5">
          <Link href="/app" className="text-2xl font-bold tracking-[-0.065em]">
            FitCheck
          </Link>
          <AppNav />
        </div>
      </header>
      {children}
    </div>
  );
}
