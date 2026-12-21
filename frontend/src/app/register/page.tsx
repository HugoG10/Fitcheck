import type { Metadata } from "next";

import { AuthShell, AuthUnavailable } from "@/components/auth/auth-shell";
import { RegisterForm } from "@/components/auth/register-form";
import { isSupabaseConfigured } from "@/lib/supabase/env";

export const metadata: Metadata = { title: "Get started" };

export default function RegisterPage() {
  return (
    <AuthShell
      title="Create your account"
      description="Confirm your email, then open your account to save a profile and start your wardrobe."
    >
      {isSupabaseConfigured() ? <RegisterForm /> : <AuthUnavailable />}
    </AuthShell>
  );
}
