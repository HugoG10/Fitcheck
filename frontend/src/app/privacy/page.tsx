import type { Metadata } from "next";

import { SiteFooter } from "@/components/landing/site-footer";
import { SiteHeader } from "@/components/landing/site-header";

export const metadata: Metadata = { title: "Privacy" };

export default function PrivacyPage() {
  return (
    <div className="min-h-svh">
      <SiteHeader />
      <main className="mx-auto max-w-3xl px-6 py-16">
        <h1 className="font-serif text-4xl">Privacy</h1>
        <p className="mt-6 text-muted-foreground">
          Final privacy copy is not published yet. The waitlist stores an email
          address, a consent time, and optional campaign parameters. An account
          stores the email used to sign in, profile details, and style
          preferences. Wardrobe photos are stored privately. Classification
          sends a clothing photo to OpenAI so FitCheck can suggest category,
          color, and similar details. You can edit every suggested field.
          Outfit suggestions use stored clothing details, not a second photo
          upload. A city you save is sent to Open-Meteo for weather. Browser
          location is used only if you choose that action, and it is not stored.
          You can download an export of your profile, wardrobe details, outfits,
          and usage records from settings. Deleting the account removes those
          records and the stored photos.
        </p>
      </main>
      <SiteFooter />
    </div>
  );
}
