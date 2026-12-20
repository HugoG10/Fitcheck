import type { Metadata } from "next";
import { redirect } from "next/navigation";

import { OnboardingForm } from "@/components/onboarding-form";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { getProfile } from "@/services/profile";

export const metadata: Metadata = { title: "Onboarding" };

export default async function OnboardingPage() {
  const { user, accessToken } = await requireUser();
  const profile = await getProfile(apiOrigin, accessToken);

  if (profile.onboarding_completed || profile.onboarding_skipped) {
    redirect("/app");
  }

  return (
    <main className="mx-auto min-h-svh max-w-3xl px-6 py-16">
      <p className="text-sm text-muted-foreground">FitCheck</p>
      <h1 className="mt-3 font-serif text-4xl">What do you like to wear?</h1>
      <p className="mt-4 max-w-xl text-muted-foreground">
        A short preference check helps later outfit suggestions. Optional
        questions can wait. Add a city later in settings if you want weather.
      </p>
      {!user.email_confirmed_at && (
        <p className="mt-6 text-sm text-muted-foreground">
          Verify your email before wardrobe tools open. You can still save
          preferences now.
        </p>
      )}
      <OnboardingForm
        apiOrigin={apiOrigin}
        accessToken={accessToken}
        profile={profile}
      />
    </main>
  );
}
