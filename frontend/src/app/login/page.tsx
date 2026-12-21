import type { Metadata } from "next";

import { AuthShell, AuthUnavailable } from "@/components/auth/auth-shell";
import { LoginForm } from "@/components/auth/login-form";
import { isSupabaseConfigured } from "@/lib/supabase/env";

export const metadata: Metadata = { title: "Sign in" };

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

export default async function LoginPage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const params = await searchParams;
  const next =
    typeof params.next === "string" &&
    params.next.startsWith("/") &&
    !params.next.startsWith("//")
      ? params.next
      : "/onboarding";

  return (
    <AuthShell
      title="Sign in"
      description="Use the email and password for your FitCheck account."
    >
      {isSupabaseConfigured() ? <LoginForm nextPath={next} /> : <AuthUnavailable />}
    </AuthShell>
  );
}
