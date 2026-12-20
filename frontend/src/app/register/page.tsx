import type { Metadata } from "next";

import { AuthShell, AuthUnavailable } from "@/components/auth/auth-shell";
import { RegisterForm } from "@/components/auth/register-form";
import { isSupabaseConfigured } from "@/lib/supabase/env";

export const metadata: Metadata = { title: "Get started" };

export default function RegisterPage() {
  return (
    <AuthShell title="Create an account">
      {isSupabaseConfigured() ? <RegisterForm /> : <AuthUnavailable />}
    </AuthShell>
  );
}
