"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { OutfitCollage } from "@/components/outfits/outfit-collage";
import { WeatherSummary } from "@/components/outfits/stylist-panel";
import { Button } from "@/components/ui/button";
import { generateOutfits, type GeneratedOutfit } from "@/services/outfits";
import { getWeather, type WeatherResponse } from "@/services/weather";

export function TodayPanel({
  apiOrigin,
  accessToken,
}: {
  apiOrigin: string;
  accessToken: string;
}) {
  const [weather, setWeather] = useState<WeatherResponse | null>(null);
  const [outfit, setOutfit] = useState<GeneratedOutfit | null>(null);
  const [message, setMessage] = useState("Loading today's recommendation.");

  useEffect(() => {
    let cancelled = false;
    async function load() {
      try {
        const nextWeather = await getWeather(apiOrigin, accessToken);
        if (!cancelled) {
          setWeather(nextWeather);
        }
        const generated = await generateOutfits(apiOrigin, accessToken, {
          occasion: "everyday",
          count: 1,
        });
        if (cancelled) {
          return;
        }
        setWeather(generated.weather);
        if (generated.limitation) {
          setOutfit(null);
          setMessage(generated.limitation.message);
          return;
        }
        setOutfit(generated.outfits[0] ?? null);
        setMessage("");
      } catch (error) {
        if (!cancelled) {
          setMessage(
            error instanceof Error
              ? error.message
              : "Today's recommendation is unavailable.",
          );
        }
      }
    }
    void load();
    return () => {
      cancelled = true;
    };
  }, [apiOrigin, accessToken]);

  return (
    <section className="mt-12 grid gap-8 lg:grid-cols-[minmax(0,1fr)_18rem]">
      <div>
        <h2 className="font-serif text-3xl">Today</h2>
        {outfit ? (
          <div className="mt-5">
            <p className="text-muted-foreground">{outfit.explanation}</p>
            <div className="mt-4">
              <OutfitCollage items={outfit.items} />
            </div>
            <Button asChild className="mt-5">
              <Link href="/app/stylist">Open stylist</Link>
            </Button>
          </div>
        ) : (
          <p className="mt-4 text-muted-foreground">{message}</p>
        )}
      </div>
      <aside className="border border-border bg-card px-5 py-5">
        <h2 className="font-serif text-2xl">Weather</h2>
        <div className="mt-4">
          {weather ? (
            <WeatherSummary weather={weather} />
          ) : (
            <p className="text-sm text-muted-foreground">Checking the forecast.</p>
          )}
        </div>
      </aside>
    </section>
  );
}
