"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { createClient } from "@/lib/supabase/client";

const schema = z.object({
  password: z.string().min(8, "Use at least 8 characters."),
});

type FormValues = z.infer<typeof schema>;

export function ResetPasswordForm() {
  const router = useRouter();
  const [message, setMessage] = useState("");
  const form = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { password: "" },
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
      router.replace("/app");
      router.refresh();
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Password update failed.",
      );
    }
  }

  return (
    <form className="mt-8" onSubmit={form.handleSubmit(onSubmit)} noValidate>
      <label className="block text-sm" htmlFor="new-password">
        New password
      </label>
      <Input
        id="new-password"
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
