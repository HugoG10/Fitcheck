"use client";

import { Activity, LoaderCircle } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { getHealth } from "@/services/health";

const states = {
  idle: { message: "Not checked", button: "Check API health" },
  checking: { message: "Checking…", button: "Checking…" },
  ok: { message: "API healthy", button: "Check again" },
  error: { message: "Check failed", button: "Check again" },
};

export function HealthCheck({ apiOrigin }: { apiOrigin: string }) {
  const [state, setState] = useState<keyof typeof states>("idle");

  async function check() {
    setState("checking");
    try {
      const health = await getHealth(apiOrigin);
      setState(health.status);
    } catch {
      setState("error");
    }
  }

  return (
    <div className="mt-6">
      <div className="flex items-center gap-4 text-sm">
        <code>GET /health</code>
        <span
          aria-hidden="true"
          className="h-4 border-l border-muted-foreground/50"
        />
        <span role="status" className="inline-flex items-center gap-2">
          <span
            aria-hidden="true"
            data-state={state}
            className="size-2 rounded-full bg-muted-foreground/60 data-[state=error]:bg-destructive data-[state=ok]:bg-success"
          />
          {states[state].message}
        </span>
      </div>
      <Button
        className="mt-9 min-w-44"
        type="button"
        disabled={state === "checking"}
        onClick={check}
      >
        {state === "checking" ? (
          <LoaderCircle aria-hidden="true" className="motion-safe:animate-spin" />
        ) : (
          <Activity aria-hidden="true" />
        )}
        {states[state].button}
      </Button>
      {state === "error" && (
        <p className="mt-4 text-sm text-destructive">
          Check the API server and allowed origins, then try again.
        </p>
      )}
    </div>
  );
}
