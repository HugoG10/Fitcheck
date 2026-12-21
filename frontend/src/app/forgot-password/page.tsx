import type { Metadata } from "next";

import { AuthShell, AuthUnavailable } from "@/components/auth/auth-shell";
import { ForgotPasswordForm } from "@/components/auth/forgot-password-form";
import { isSupabaseConfigured } from "@/lib/supabase/env";

export const metadata: Metadata = { title: "Forgot password" };

export default function ForgotPasswordPage() {
  return (
    <AuthShell
      title="Reset your password"
      description="Enter the email on the account and we will send a reset link if it exists."
    >
      {isSupabaseConfigured() ? (
        <ForgotPasswordForm />
      ) : (
        <AuthUnavailable />
      )}
    </AuthShell>
  );
}
