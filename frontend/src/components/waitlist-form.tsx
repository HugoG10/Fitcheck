"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { captureMarketingEvent } from "@/lib/analytics";
import { joinWaitlist } from "@/services/waitlist";

const schema = z.object({
  email: z.email("Enter a valid email address."),
  consent: z.boolean().refine((value) => value, {
    message: "Consent is required to join the waitlist.",
  }),
  website: z.string().max(200),
});

type FormValues = z.infer<typeof schema>;

function utmFromLocation(): Record<string, string> {
  if (typeof window === "undefined") {
    return {};
  }
  const params = new URLSearchParams(window.location.search);
  const values: Record<string, string> = {};
  for (const key of [
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_content",
    "utm_term",
  ]) {
    const value = params.get(key);
    if (value) {
      values[key] = value;
    }
  }
  return values;
}

export function WaitlistForm({ apiOrigin }: { apiOrigin: string }) {
  const utm = useMemo(() => utmFromLocation(), []);
  const [result, setResult] = useState<"idle" | "success" | "error">("idle");
  const [message, setMessage] = useState("");
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { email: "", consent: false, website: "" },
  });

  async function onSubmit(values: FormValues) {
    setResult("idle");
    setMessage("");
    try {
      await joinWaitlist(apiOrigin, { ...values, consent: true, ...utm });
      captureMarketingEvent("waitlist_registered", {
        utm_source: utm.utm_source,
        utm_medium: utm.utm_medium,
        utm_campaign: utm.utm_campaign,
      });
      setResult("success");
      setMessage("You are on the waitlist. We will write when accounts open.");
      form.reset({ email: "", consent: false, website: "" });
    } catch (error) {
      setResult("error");
      setMessage(
        error instanceof Error ? error.message : "Waitlist registration failed",
      );
    }
  }

  if (result === "success") {
    return (
      <p role="status" className="mt-6 text-base text-success">
        {message}
      </p>
    );
  }

  return (
    <form
      className="mt-8 max-w-md"
      onSubmit={form.handleSubmit(onSubmit)}
      noValidate
    >
      <label className="block text-sm" htmlFor="waitlist-email">
        Email
      </label>
      <Input
        id="waitlist-email"
        className="mt-2"
        type="email"
        autoComplete="email"
        aria-invalid={Boolean(form.formState.errors.email)}
        {...form.register("email")}
      />
      {form.formState.errors.email && (
        <p className="mt-2 text-sm text-destructive">
          {form.formState.errors.email.message}
        </p>
      )}
      <div className="hidden" aria-hidden="true">
        <label htmlFor="waitlist-website">Website</label>
        <input
          id="waitlist-website"
          tabIndex={-1}
          autoComplete="off"
          {...form.register("website")}
        />
      </div>
      <label className="mt-4 flex items-start gap-3 text-sm text-muted-foreground">
        <input
          className="mt-1 size-4 accent-foreground"
          type="checkbox"
          {...form.register("consent")}
        />
        <span>
          I agree that FitCheck may store this email to contact me about early
          access. Account signup is not open yet.
        </span>
      </label>
      {form.formState.errors.consent && (
        <p className="mt-2 text-sm text-destructive">
          {form.formState.errors.consent.message}
        </p>
      )}
      <Button className="mt-5" type="submit" disabled={form.formState.isSubmitting}>
        {form.formState.isSubmitting ? "Joining…" : "Get early access"}
      </Button>
      {result === "error" && (
        <p className="mt-3 text-sm text-destructive" role="alert">
          {message}
        </p>
      )}
    </form>
  );
}
