import { ArrowUpRight } from "lucide-react";
import Image from "next/image";

import { HealthCheck } from "@/components/health-check";
import { Button } from "@/components/ui/button";
import { apiOrigin } from "@/lib/config";

export default function Home() {
  return (
    <div className="mx-auto flex min-h-svh max-w-7xl flex-col px-6 sm:px-12 lg:px-16">
      <header className="flex items-center justify-between border-b border-border py-5 sm:py-7">
        <span className="text-2xl font-bold tracking-[-0.065em]">FitCheck</span>
        <Button asChild variant="ghost" className="-mr-3 px-3">
          <a href={`${apiOrigin}/docs`}>
            API docs <ArrowUpRight aria-hidden="true" />
          </a>
        </Button>
      </header>
      <main className="grid flex-1 content-center items-center gap-6 py-12 md:grid-cols-2 md:pb-24">
        <div className="lg:pl-10">
          <p className="flex items-center gap-3 text-xs font-medium tracking-[0.2em] uppercase">
            <span aria-hidden="true" className="h-0.5 w-10 bg-accent" />
            Phase 01
          </p>
          <h1 className="mt-5 font-serif text-[clamp(2.75rem,13vw,6.5rem)] leading-none tracking-[-0.065em] md:text-[clamp(3rem,7.5vw,6.5rem)]">
            Foundation<span className="text-accent">.</span>
          </h1>
          <HealthCheck apiOrigin={apiOrigin} />
        </div>
        <Image
          src="/labels.svg"
          alt=""
          width={520}
          height={500}
          className="w-full max-w-72 justify-self-center md:max-w-lg"
          priority
        />
      </main>
    </div>
  );
}
