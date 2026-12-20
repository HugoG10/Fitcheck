import type { Metadata } from "next";
import Link from "next/link";

import { Button } from "@/components/ui/button";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { getProfile } from "@/services/profile";

export const metadata: Metadata = { title: "Home" };

export default async function AppHomePage() {
  const { accessToken } = await requireUser();
  const profile = await getProfile(apiOrigin, accessToken);
  const name = profile.display_name ?? "there";

  return (
    <main className="mx-auto max-w-6xl px-6 py-16">
      <h1 className="font-serif text-4xl">Hello, {name}.</h1>
      <p className="mt-4 max-w-2xl text-muted-foreground">
        Your account is ready. Wardrobe upload and outfit generation arrive in
        the next phase. Preferences stay on this account.
      </p>
      {!profile.email_verified && (
        <p className="mt-6 text-sm text-muted-foreground">
          Verify your email before wardrobe and stylist tools can be used.
        </p>
      )}
      {!profile.onboarding_completed && !profile.onboarding_skipped && (
        <Button asChild className="mt-8">
          <Link href="/onboarding">Finish onboarding</Link>
        </Button>
      )}
    </main>
  );
}
