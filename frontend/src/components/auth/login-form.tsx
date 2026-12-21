"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { PasswordField } from "@/components/auth/password-field";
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
    <form onSubmit={form.handleSubmit(onSubmit)} noValidate>
      <h2 className="font-serif text-3xl">Welcome back</h2>
      <p className="mt-3 text-sm text-muted-foreground">
        Sign in to open your wardrobe and account.
      </p>
      <label className="mt-8 block text-sm" htmlFor="login-email">
        Email
      </label>
      <Input
        id="login-email"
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
      <div className="mt-4">
        <PasswordField
          id="login-password"
          label="Password"
          autoComplete="current-password"
          error={form.formState.errors.password?.message}
          registration={form.register("password")}
        />
      </div>
      <Button className="mt-6 w-full" type="submit" disabled={form.formState.isSubmitting}>
        {form.formState.isSubmitting ? "Signing in…" : "Sign in"}
      </Button>
      {message && (
        <p className="mt-3 text-sm text-destructive" role="alert">
          {message}
        </p>
      )}
      <p className="mt-6 text-sm text-muted-foreground">
        <Link href="/forgot-password" className="text-foreground underline-offset-4 hover:underline">
          Forgot password
        </Link>
        {" · "}
        <Link href="/register" className="text-foreground underline-offset-4 hover:underline">
          Create an account
        </Link>
      </p>
    </form>
  );
}
