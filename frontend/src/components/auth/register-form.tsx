"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { appOrigin } from "@/lib/config";
import { createClient } from "@/lib/supabase/client";

const schema = z.object({
  email: z.email("Enter a valid email address."),
  password: z.string().min(8, "Use at least 8 characters."),
});

type FormValues = z.infer<typeof schema>;

export function RegisterForm() {
  const [message, setMessage] = useState("");
  const [done, setDone] = useState(false);
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { email: "", password: "" },
  });

  async function onSubmit(values: FormValues) {
    setMessage("");
    try {
      const supabase = createClient();
      const { error } = await supabase.auth.signUp({
        email: values.email,
        password: values.password,
        options: { emailRedirectTo: `${appOrigin}/auth/callback` },
      });
      if (error) {
        setMessage(error.message);
        return;
      }
      setDone(true);
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Account creation failed.",
      );
    }
  }

  if (done) {
    return (
      <p className="mt-6 text-muted-foreground" role="status">
        Check your email to verify the account, then sign in. Local development
        mail is captured by the Supabase inbox, not delivered to a real mailbox.
      </p>
    );
  }

  return (
    <form className="mt-8" onSubmit={form.handleSubmit(onSubmit)} noValidate>
      <label className="block text-sm" htmlFor="register-email">
        Email
      </label>
      <Input
        id="register-email"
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
      <label className="mt-4 block text-sm" htmlFor="register-password">
        Password
      </label>
      <Input
        id="register-password"
        className="mt-2"
        type="password"
        autoComplete="new-password"
        {...form.register("password")}
      />
      {form.formState.errors.password && (
        <p className="mt-2 text-sm text-destructive">
          {form.formState.errors.password.message}
        </p>
      )}
      <Button className="mt-6" type="submit" disabled={form.formState.isSubmitting}>
        {form.formState.isSubmitting ? "Creating account…" : "Create account"}
      </Button>
      {message && (
        <p className="mt-3 text-sm text-destructive" role="alert">
          {message}
        </p>
      )}
      <p className="mt-6 text-sm text-muted-foreground">
        Already have an account? <Link href="/login">Sign in</Link>
      </p>
    </form>
  );
}
