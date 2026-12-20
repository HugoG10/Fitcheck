import type { ReactNode } from "react";
import Link from "next/link";

import { requireUser } from "@/lib/session";

export default async function AppLayout({ children }: { children: ReactNode }) {
  await requireUser();
  return (
    <div className="min-h-svh">
      <header className="border-b border-border">
        <div className="mx-auto flex max-w-6xl flex-col gap-4 px-6 py-5 sm:flex-row sm:items-center sm:justify-between">
          <Link href="/app" className="text-2xl font-bold tracking-[-0.065em]">
            FitCheck
          </Link>
          <nav aria-label="Account" className="flex gap-5 text-sm">
            <Link href="/app">Home</Link>
            <Link href="/app/settings">Settings</Link>
          </nav>
        </div>
      </header>
      {children}
    </div>
  );
}
