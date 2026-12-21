import type { Metadata } from "next";

import { AccountSummary } from "@/components/account/account-summary";
import { SettingsForm } from "@/components/settings-form";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { getProfile } from "@/services/profile";

export const metadata: Metadata = { title: "Account" };

export default async function SettingsPage() {
  const { accessToken } = await requireUser();
  const profile = await getProfile(apiOrigin, accessToken);

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <p className="text-xs font-medium tracking-[0.2em] uppercase">Account</p>
      <h1 className="mt-3 font-serif text-4xl tracking-[-0.04em]">Your account</h1>
      <p className="mt-4 max-w-2xl text-muted-foreground">
        Review the email you signed in with, update your profile, or leave the
        account.
      </p>
      <div className="mt-10 grid gap-8">
        <AccountSummary profile={profile} />
        <SettingsForm
          apiOrigin={apiOrigin}
          accessToken={accessToken}
          profile={profile}
        />
      </div>
    </main>
  );
}
