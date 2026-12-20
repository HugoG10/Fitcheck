"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { createClient } from "@/lib/supabase/client";

const schema = z.object({
  email: z.email("Enter a valid email address."),
  password: z.string().min(8, "Use at least 8 characters."),
});

type FormValues = z.infer<typeof schema>;

export function LoginForm({ nextPath }: { nextPath: string }) {
  const router = useRouter();
  const [message, setMessage] = useState("");
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { email: "", password: "" },
  });

  async function onSubmit(values: FormValues) {
    setMessage("");
    try {
      const supabase = createClient();
      const { error } = await supabase.auth.signInWithPassword(values);
      if (error) {
        setMessage(error.message);
        return;
      }
      router.replace(nextPath);
      router.refresh();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Sign in failed.");
    }
  }

  return (
    <form className="mt-8" onSubmit={form.handleSubmit(onSubmit)} noValidate>
      <label className="block text-sm" htmlFor="login-email">
        Email
      </label>
      <Input
        id="login-email"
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
      <label className="mt-4 block text-sm" htmlFor="login-password">
        Password
      </label>
      <Input
        id="login-password"
        className="mt-2"
        type="password"
        autoComplete="current-password"
        {...form.register("password")}
      />
      {form.formState.errors.password && (
        <p className="mt-2 text-sm text-destructive">
          {form.formState.errors.password.message}
        </p>
      )}
      <Button className="mt-6" type="submit" disabled={form.formState.isSubmitting}>
        {form.formState.isSubmitting ? "Signing in…" : "Sign in"}
      </Button>
      {message && (
        <p className="mt-3 text-sm text-destructive" role="alert">
          {message}
        </p>
      )}
      <p className="mt-6 text-sm text-muted-foreground">
        <Link href="/forgot-password">Forgot password</Link>
        {" · "}
        <Link href="/register">Create an account</Link>
      </p>
    </form>
  );
}
