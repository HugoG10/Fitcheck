"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { appOrigin } from "@/lib/config";
import { createClient } from "@/lib/supabase/client";

const schema = z.object({
  email: z.email("Enter a valid email address."),
});

type FormValues = z.infer<typeof schema>;

export function ForgotPasswordForm() {
  const [done, setDone] = useState(false);
  const [message, setMessage] = useState("");
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { email: "" },
  });

  async function onSubmit(values: FormValues) {
    setMessage("");
    try {
      const supabase = createClient();
      const { error } = await supabase.auth.resetPasswordForEmail(values.email, {
        redirectTo: `${appOrigin}/auth/callback?next=/reset-password`,
      });
      if (error) {
        setMessage(error.message);
        return;
      }
      setDone(true);
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Password reset failed.",
      );
    }
  }

  if (done) {
    return (
      <div role="status">
        <h2 className="font-serif text-3xl">Check your email</h2>
        <p className="mt-4 text-muted-foreground">
          If that email has an account, a reset link is on its way.
        </p>
      </div>
    );
  }

  return (
    <form onSubmit={form.handleSubmit(onSubmit)} noValidate>
      <h2 className="font-serif text-3xl">Forgot password</h2>
      <p className="mt-3 text-sm text-muted-foreground">
        We will email a link if the account exists.
      </p>
      <label className="mt-8 block text-sm" htmlFor="reset-email">
        Email
      </label>
      <Input
        id="reset-email"
        className="mt-2"
        type="email"
        autoComplete="email"
        {...form.register("email")}
      />
      {form.formState.errors.email && (
        <p className="mt-2 text-sm text-destructive">
          {form.formState.errors.email.message}
        </p>
      )}
      <Button className="mt-6" type="submit" disabled={form.formState.isSubmitting}>
        {form.formState.isSubmitting ? "Sending…" : "Send reset link"}
      </Button>
      {message && (
        <p className="mt-3 text-sm text-destructive" role="alert">
          {message}
        </p>
      )}
    </form>
  );
}
