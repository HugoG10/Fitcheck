import type { Metadata } from "next";
import Link from "next/link";

import { StylistPanel } from "@/components/outfits/stylist-panel";
import { Button } from "@/components/ui/button";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { getProfile } from "@/services/profile";
import { listWardrobe } from "@/services/wardrobe";
import { getWeather, type WeatherResponse } from "@/services/weather";

export const metadata: Metadata = { title: "AI Stylist" };

export default async function StylistPage() {
  const { accessToken } = await requireUser();
  const profile = await getProfile(apiOrigin, accessToken);

  if (!profile.email_verified) {
    return (
      <main className="mx-auto max-w-3xl px-6 py-16">
        <h1 className="font-serif text-4xl">AI Stylist</h1>
        <p className="mt-4 text-muted-foreground">
          Verify your email before generating outfits.
        </p>
      </main>
    );
  }

  const wardrobe = await listWardrobe(apiOrigin, accessToken, { limit: 100 });
  const weather =
    (await getWeather(apiOrigin, accessToken).catch(() => null)) ??
    unavailableWeather();

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <h1 className="font-serif text-4xl">AI Stylist</h1>
      <p className="mt-4 max-w-2xl text-muted-foreground">
        Outfits use clothes you already own. FitCheck does not invent garments.
      </p>
      {wardrobe.items.length === 0 ? (
        <section className="mt-10 border border-border bg-card px-6 py-10">
          <h2 className="font-serif text-3xl">Add clothes first.</h2>
          <p className="mt-4 text-muted-foreground">
            The stylist needs tops or a dress, bottoms when needed, and shoes.
          </p>
          <Button asChild className="mt-6">
            <Link href="/app/wardrobe">Add clothing</Link>
          </Button>
        </section>
      ) : (
        <StylistPanel
          apiOrigin={apiOrigin}
          accessToken={accessToken}
          wardrobe={wardrobe.items}
          initialWeather={weather}
        />
      )}
    </main>
  );
}

function unavailableWeather(): WeatherResponse {
  return {
    available: false,
    city: null,
    temperature_c: null,
    condition: null,
    weather_code: null,
    precipitation_mm: null,
    wind_kmh: null,
    attribution: "Weather data by Open-Meteo.com",
    message: "Weather is unavailable. Outfits can still be generated.",
  };
}
