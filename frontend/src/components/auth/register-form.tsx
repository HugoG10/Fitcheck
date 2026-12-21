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
import { appOrigin } from "@/lib/config";
import { createClient } from "@/lib/supabase/client";

const schema = z
  .object({
    email: z.email("Enter a valid email address."),
    password: z.string().min(8, "Use at least 8 characters."),
    confirm: z.string().min(8, "Confirm the password."),
  })
  .refine((values) => values.password === values.confirm, {
    message: "Passwords need to match.",
    path: ["confirm"],
  });

type FormValues = z.infer<typeof schema>;

export function RegisterForm() {
  const router = useRouter();
  const [message, setMessage] = useState("");
  const [createdEmail, setCreatedEmail] = useState("");
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { email: "", password: "", confirm: "" },
  });

  async function onSubmit(values: FormValues) {
    setMessage("");
    try {
      const supabase = createClient();
      const { data, error } = await supabase.auth.signUp({
        email: values.email,
        password: values.password,
        options: { emailRedirectTo: `${appOrigin}/auth/callback` },
      });
      if (error) {
        setMessage(error.message);
        return;
      }
      if (data.session) {
        router.replace("/onboarding");
        router.refresh();
        return;
      }
      setCreatedEmail(values.email);
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Account creation failed.",
      );
    }
  }

  if (createdEmail) {
    return (
      <div role="status">
        <h2 className="font-serif text-3xl">Check your email</h2>
        <p className="mt-4 text-muted-foreground">
          We sent a confirmation link to{" "}
          <span className="text-foreground">{createdEmail}</span>. Open it, then
          sign in to view your account.
        </p>
        <ol className="mt-6 grid gap-3 text-sm text-muted-foreground">
          <li>1. Confirm the email from your inbox.</li>
          <li>2. Sign in with the same email and password.</li>
          <li>3. Open your account to review your profile and preferences.</li>
        </ol>
        <Button asChild className="mt-8">
          <Link href="/login">Go to sign in</Link>
        </Button>
      </div>
    );
  }

  return (
    <form onSubmit={form.handleSubmit(onSubmit)} noValidate>
      <h2 className="font-serif text-3xl">Create an account</h2>
      <p className="mt-3 text-sm text-muted-foreground">
        Use an email you can confirm. Your password needs at least 8 characters.
      </p>
      <label className="mt-8 block text-sm" htmlFor="register-email">
        Email
      </label>
      <Input
        id="register-email"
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
          id="register-password"
          label="Password"
          autoComplete="new-password"
          error={form.formState.errors.password?.message}
          registration={form.register("password")}
        />
      </div>
      <div className="mt-4">
        <PasswordField
          id="register-confirm"
          label="Confirm password"
          autoComplete="new-password"
          error={form.formState.errors.confirm?.message}
          registration={form.register("confirm")}
        />
      </div>
      <Button className="mt-6 w-full" type="submit" disabled={form.formState.isSubmitting}>
        {form.formState.isSubmitting ? "Creating account…" : "Create account"}
      </Button>
      {message && (
        <p className="mt-3 text-sm text-destructive" role="alert">
          {message}
        </p>
      )}
      <p className="mt-6 text-sm text-muted-foreground">
        Already have an account?{" "}
        <Link href="/login" className="text-foreground underline-offset-4 hover:underline">
          Sign in
        </Link>
      </p>
    </form>
  );
}
