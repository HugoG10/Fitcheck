"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { PasswordField } from "@/components/auth/password-field";
import { Button } from "@/components/ui/button";
import { createClient } from "@/lib/supabase/client";

const schema = z
  .object({
    password: z.string().min(8, "Use at least 8 characters."),
    confirm: z.string().min(8, "Confirm the password."),
  })
  .refine((values) => values.password === values.confirm, {
    message: "Passwords need to match.",
    path: ["confirm"],
  });

type FormValues = z.infer<typeof schema>;

export function ResetPasswordForm() {
  const router = useRouter();
  const [message, setMessage] = useState("");
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { password: "", confirm: "" },
  });

  async function onSubmit(values: FormValues) {
    setMessage("");
    try {
      const supabase = createClient();
      const { error } = await supabase.auth.updateUser({
        password: values.password,
      });
      if (error) {
        setMessage(error.message);
        return;
      }
      router.replace("/app/settings");
      router.refresh();
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Password update failed.",
      );
    }
  }

  return (
    <form onSubmit={form.handleSubmit(onSubmit)} noValidate>
      <h2 className="font-serif text-3xl">Choose a new password</h2>
      <p className="mt-3 text-sm text-muted-foreground">
        Use at least 8 characters, then confirm it.
      </p>
      <div className="mt-8">
        <PasswordField
          id="new-password"
          label="New password"
          autoComplete="new-password"
          error={form.formState.errors.password?.message}
          registration={form.register("password")}
        />
      </div>
      <div className="mt-4">
        <PasswordField
          id="confirm-password"
          label="Confirm password"
          autoComplete="new-password"
          error={form.formState.errors.confirm?.message}
          registration={form.register("confirm")}
        />
      </div>
      <Button className="mt-6 w-full" type="submit" disabled={form.formState.isSubmitting}>
        {form.formState.isSubmitting ? "Saving…" : "Save password"}
      </Button>
      {message && (
        <p className="mt-3 text-sm text-destructive" role="alert">
          {message}
        </p>
      )}
    </form>
  );
}
