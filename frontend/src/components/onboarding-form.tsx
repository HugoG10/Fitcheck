"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { aesthetics, fits, occasions } from "@/lib/preferences";
import { updateProfile, type ProfileResponse } from "@/services/profile";

export function OnboardingForm({
  apiOrigin,
  accessToken,
  profile,
}: {
  apiOrigin: string;
  accessToken: string;
  profile: ProfileResponse;
}) {
  const router = useRouter();
  const [selected, setSelected] = useState<string[]>(profile.preferences.aesthetics);
  const [colors, setColors] = useState(profile.preferences.favorite_colors.join(", "));
  const [selectedFits, setSelectedFits] = useState(profile.preferences.preferred_fits);
  const [selectedOccasions, setSelectedOccasions] = useState(
    profile.preferences.typical_occasions,
  );
  const [goals, setGoals] = useState(profile.preferences.styling_goals ?? "");
  const [message, setMessage] = useState("");
  const [pending, setPending] = useState(false);

  function toggle(list: string[], value: string, setter: (next: string[]) => void) {
    setter(list.includes(value) ? list.filter((item) => item !== value) : [...list, value]);
  }

  async function save(complete: boolean, skip: boolean) {
    setPending(true);
    setMessage("");
    try {
      await updateProfile(apiOrigin, accessToken, {
        complete_onboarding: complete,
        skip_onboarding: skip,
        preferences: {
          aesthetics: selected,
          favorite_colors: colors
            .split(",")
            .map((value) => value.trim())
            .filter(Boolean),
          preferred_fits: selectedFits,
          typical_occasions: selectedOccasions,
          styling_goals: goals.trim() || null,
        },
      });
      router.replace("/app");
      router.refresh();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not save preferences.");
    } finally {
      setPending(false);
    }
  }

  return (
    <form
      className="mt-10"
      onSubmit={(event) => {
        event.preventDefault();
        void save(true, false);
      }}
    >
      <fieldset>
        <legend className="text-lg">Preferred aesthetics</legend>
        <p className="mt-2 text-sm text-muted-foreground">
          Choose at least one. You can change this later.
        </p>
        <div className="mt-4 flex flex-wrap gap-2">
          {aesthetics.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`min-h-11 rounded-md border px-4 text-sm ${
                selected.includes(item.id)
                  ? "border-foreground bg-foreground text-card"
                  : "border-border bg-card"
              }`}
              aria-pressed={selected.includes(item.id)}
              onClick={() => toggle(selected, item.id, setSelected)}
            >
              {item.label}
            </button>
          ))}
        </div>
      </fieldset>

      <label className="mt-8 block text-sm" htmlFor="favorite-colors">
        Favorite colors
      </label>
      <Input
        id="favorite-colors"
        className="mt-2"
        value={colors}
        onChange={(event) => setColors(event.target.value)}
        placeholder="Optional, comma separated"
      />

      <fieldset className="mt-8">
        <legend className="text-sm">Preferred fits</legend>
        <div className="mt-3 flex flex-wrap gap-2">
          {fits.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`min-h-11 rounded-md border px-4 text-sm ${
                selectedFits.includes(item.id)
                  ? "border-foreground bg-foreground text-card"
                  : "border-border bg-card"
              }`}
              aria-pressed={selectedFits.includes(item.id)}
              onClick={() => toggle(selectedFits, item.id, setSelectedFits)}
            >
              {item.label}
            </button>
          ))}
        </div>
      </fieldset>

      <fieldset className="mt-8">
        <legend className="text-sm">Typical occasions</legend>
        <div className="mt-3 flex flex-wrap gap-2">
          {occasions.map((item) => (
            <button
              key={item.id}
              type="button"
              className={`min-h-11 rounded-md border px-4 text-sm ${
                selectedOccasions.includes(item.id)
                  ? "border-foreground bg-foreground text-card"
                  : "border-border bg-card"
              }`}
              aria-pressed={selectedOccasions.includes(item.id)}
              onClick={() => toggle(selectedOccasions, item.id, setSelectedOccasions)}
            >
              {item.label}
            </button>
          ))}
        </div>
      </fieldset>

      <label className="mt-8 block text-sm" htmlFor="styling-goals">
        Styling goals
      </label>
      <Input
        id="styling-goals"
        className="mt-2"
        value={goals}
        onChange={(event) => setGoals(event.target.value)}
        placeholder="Optional"
      />

      <div className="mt-8 flex flex-wrap gap-3">
        <Button type="submit" disabled={pending || selected.length === 0}>
          {pending ? "Saving…" : "Save and continue"}
        </Button>
        <Button
          type="button"
          variant="ghost"
          disabled={pending}
          onClick={() => void save(false, true)}
        >
          Skip optional questions
        </Button>
      </div>
      {message && (
        <p className="mt-3 text-sm text-destructive" role="alert">
          {message}
        </p>
      )}
    </form>
  );
}
