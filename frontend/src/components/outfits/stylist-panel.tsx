"use client";

import { useState } from "react";

import { OutfitCollage } from "@/components/outfits/outfit-collage";
import { Button } from "@/components/ui/button";
import { occasions } from "@/lib/occasions";
import {
  createOutfit,
  generateOutfits,
  saveOutfitFeedback,
  type GenerateResponse,
  type Occasion,
} from "@/services/outfits";
import type { WardrobeItem } from "@/services/wardrobe";
import { getWeather, type WeatherResponse } from "@/services/weather";

export function StylistPanel({
  apiOrigin,
  accessToken,
  wardrobe,
  initialWeather,
}: {
  apiOrigin: string;
  accessToken: string;
  wardrobe: WardrobeItem[];
  initialWeather: WeatherResponse;
}) {
  const [occasion, setOccasion] = useState<Occasion>("everyday");
  const [notes, setNotes] = useState("");
  const [pinned, setPinned] = useState<string[]>([]);
  const [result, setResult] = useState<GenerateResponse | null>(null);
  const [weather, setWeather] = useState(initialWeather);
  const [savedIds, setSavedIds] = useState<Record<number, string>>({});
  const [message, setMessage] = useState("");
  const [pending, setPending] = useState(false);

  async function generate() {
    setPending(true);
    setMessage("");
    try {
      const next = await generateOutfits(apiOrigin, accessToken, {
        occasion,
        count: 3,
        pinned_item_ids: pinned,
        notes: notes.trim() || undefined,
      });
      setResult(next);
      setWeather(next.weather);
      setSavedIds({});
      if (next.limitation) {
        setMessage(next.limitation.message);
      } else if (!next.model_used) {
        setMessage(
          "The model was unavailable, so these outfits use FitCheck's wardrobe rules.",
        );
      }
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not generate outfits.");
    } finally {
      setPending(false);
    }
  }

  async function locate() {
    if (!navigator.geolocation) {
      setMessage("This browser cannot share a location.");
      return;
    }
    setPending(true);
    navigator.geolocation.getCurrentPosition(
      async (position) => {
        try {
          const next = await getWeather(apiOrigin, accessToken, {
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
          });
          setWeather(next);
          setMessage("");
        } catch (error) {
          setMessage(
            error instanceof Error ? error.message : "Weather is unavailable.",
          );
        } finally {
          setPending(false);
        }
      },
      () => {
        setPending(false);
        setMessage("Location was not shared. Weather still uses your saved city.");
      },
    );
  }

  async function save(index: number) {
    const outfit = result?.outfits[index];
    if (!outfit) {
      return;
    }
    setPending(true);
    try {
      const saved = await createOutfit(apiOrigin, accessToken, {
        name: outfit.name,
        source: outfit.source,
        occasion: outfit.occasion,
        explanation: `${outfit.explanation} ${outfit.advice}`.trim(),
        item_ids: outfit.items.map((item) => item.id),
      });
      setSavedIds((current) => ({ ...current, [index]: saved.id }));
      setMessage("Saved to your lookbook.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not save that outfit.");
    } finally {
      setPending(false);
    }
  }

  async function react(index: number, liked: boolean) {
    const outfit = result?.outfits[index];
    if (!outfit) {
      return;
    }
    setPending(true);
    try {
      let outfitId = savedIds[index];
      if (!outfitId) {
        const saved = await createOutfit(apiOrigin, accessToken, {
          name: outfit.name,
          source: outfit.source,
          occasion: outfit.occasion,
          explanation: `${outfit.explanation} ${outfit.advice}`.trim(),
          item_ids: outfit.items.map((item) => item.id),
        });
        outfitId = saved.id;
        setSavedIds((current) => ({ ...current, [index]: saved.id }));
      }
      await saveOutfitFeedback(apiOrigin, accessToken, outfitId, { liked });
      setMessage(liked ? "Marked as liked." : "Marked as disliked.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not save feedback.");
    } finally {
      setPending(false);
    }
  }

  function togglePin(itemId: string) {
    setPinned((current) =>
      current.includes(itemId)
        ? current.filter((value) => value !== itemId)
        : [...current, itemId],
    );
  }

  return (
    <div className="mt-10 space-y-10">
      <section className="border border-border bg-card px-5 py-5">
        <WeatherSummary weather={weather} />
        <Button
          type="button"
          variant="ghost"
          className="mt-4"
          onClick={locate}
          disabled={pending}
        >
          Use my location once
        </Button>
      </section>

      <form
        className="space-y-5"
        onSubmit={(event) => {
          event.preventDefault();
          void generate();
        }}
      >
        <label className="block text-sm" htmlFor="occasion">
          Occasion
          <select
            id="occasion"
            className="mt-2 block w-full border border-border bg-card px-3 py-2"
            value={occasion}
            onChange={(event) => setOccasion(event.target.value as Occasion)}
          >
            {occasions.map((option) => (
              <option key={option.id} value={option.id}>
                {option.label}
              </option>
            ))}
          </select>
        </label>
        <label className="block text-sm" htmlFor="notes">
          Notes
          <textarea
            id="notes"
            className="mt-2 block min-h-24 w-full border border-border bg-card px-3 py-2"
            maxLength={280}
            value={notes}
            onChange={(event) => setNotes(event.target.value)}
          />
        </label>
        {wardrobe.length > 0 && (
          <fieldset>
            <legend className="text-sm">Keep these pieces</legend>
            <ul className="mt-3 grid gap-2 sm:grid-cols-2">
              {wardrobe.map((item) => (
                <li key={item.id}>
                  <label className="flex items-center gap-2 text-sm">
                    <input
                      type="checkbox"
                      checked={pinned.includes(item.id)}
                      onChange={() => togglePin(item.id)}
                    />
                    {item.name ?? "Untitled item"}
                  </label>
                </li>
              ))}
            </ul>
          </fieldset>
        )}
        <Button type="submit" disabled={pending}>
          {pending ? "Working…" : result ? "Regenerate" : "Generate outfits"}
        </Button>
      </form>

      {message && <p className="text-sm text-muted-foreground">{message}</p>}

      {result?.outfits.map((outfit, index) => (
        <article key={`${outfit.name}-${index}`} className="border border-border px-5 py-5">
          <p className="text-sm text-muted-foreground">
            {outfit.source === "fallback" ? "Wardrobe rules" : "Model suggestion"}
          </p>
          <h2 className="mt-2 font-serif text-3xl">{outfit.name}</h2>
          <p className="mt-3 text-muted-foreground">{outfit.explanation}</p>
          <p className="mt-2 text-sm">{outfit.advice}</p>
          <p className="mt-2 text-sm text-muted-foreground">
            {outfit.weather_suitability}
          </p>
          <div className="mt-5">
            <OutfitCollage items={outfit.items} />
          </div>
          <div className="mt-5 flex flex-wrap gap-3">
            <Button type="button" onClick={() => void save(index)} disabled={pending}>
              {savedIds[index] ? "Saved" : "Save"}
            </Button>
            <Button
              type="button"
              variant="ghost"
              onClick={() => void react(index, true)}
              disabled={pending}
            >
              Like
            </Button>
            <Button
              type="button"
              variant="ghost"
              onClick={() => void react(index, false)}
              disabled={pending}
            >
              Dislike
            </Button>
          </div>
        </article>
      ))}
    </div>
  );
}

export function WeatherSummary({ weather }: { weather: WeatherResponse }) {
  if (!weather.available) {
    return (
      <div>
        <p>{weather.message ?? "Weather is unavailable."}</p>
        <WeatherAttribution attribution={weather.attribution} />
      </div>
    );
  }
  return (
    <div>
      <p className="font-serif text-2xl">
        {weather.city ?? "Current location"}
        {weather.temperature_c !== null ? ` · ${Math.round(weather.temperature_c)}°C` : ""}
      </p>
      <p className="mt-2 text-muted-foreground">
        {[weather.condition, weather.wind_kmh !== null ? `${Math.round(weather.wind_kmh)} km/h wind` : null]
          .filter(Boolean)
          .join(" · ")}
      </p>
      <WeatherAttribution attribution={weather.attribution} />
    </div>
  );
}

function WeatherAttribution({ attribution }: { attribution: string }) {
  return (
    <p className="mt-2 text-sm text-muted-foreground">
      <a href="https://open-meteo.com/">{attribution}</a>
      {" · "}
      <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>
      {". City names use GeoNames via Open-Meteo. FitCheck shortens the forecast into a condition label."}
    </p>
  );
}
