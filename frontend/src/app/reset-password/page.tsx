import type { Metadata } from "next";

import { AuthShell, AuthUnavailable } from "@/components/auth/auth-shell";
import { ResetPasswordForm } from "@/components/auth/reset-password-form";
import { isSupabaseConfigured } from "@/lib/supabase/env";

export const metadata: Metadata = { title: "Choose a new password" };

export default function ResetPasswordPage() {
  return (
    <AuthShell
      title="Choose a new password"
      description="Save a new password, then return to your account."
    >
      {isSupabaseConfigured() ? <ResetPasswordForm /> : <AuthUnavailable />}
    </AuthShell>
  );
}
