import type { Metadata } from "next";

import { SettingsForm } from "@/components/settings-form";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { getProfile } from "@/services/profile";

export const metadata: Metadata = { title: "Settings" };

export default async function SettingsPage() {
  const { accessToken } = await requireUser();
  const profile = await getProfile(apiOrigin, accessToken);

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <h1 className="font-serif text-4xl">Settings</h1>
      <p className="mt-4 text-muted-foreground">
        Update your profile and style preferences, or leave the account.
      </p>
      <SettingsForm
        apiOrigin={apiOrigin}
        accessToken={accessToken}
        profile={profile}
      />
    </main>
  );
}
