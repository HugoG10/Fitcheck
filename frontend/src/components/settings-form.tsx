"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { aesthetics, fits, occasions } from "@/lib/preferences";
import { createClient } from "@/lib/supabase/client";
import {
  deleteAccount,
  exportAccount,
  updateProfile,
  type ProfileResponse,
} from "@/services/profile";

export function SettingsForm({
  apiOrigin,
  accessToken,
  profile,
}: {
  apiOrigin: string;
  accessToken: string;
  profile: ProfileResponse;
}) {
  const router = useRouter();
  const [displayName, setDisplayName] = useState(profile.display_name ?? "");
  const [city, setCity] = useState(profile.city ?? "");
  const [selected, setSelected] = useState(profile.preferences.aesthetics);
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

  async function save() {
    setPending(true);
    setMessage("");
    try {
      await updateProfile(apiOrigin, accessToken, {
        display_name: displayName.trim() || null,
        city: city.trim() || null,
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
      setMessage("Saved.");
      router.refresh();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not save settings.");
    } finally {
      setPending(false);
    }
  }

  async function logout() {
    const supabase = createClient();
    await supabase.auth.signOut();
    router.replace("/");
    router.refresh();
  }

  async function downloadExport() {
    setPending(true);
    setMessage("");
    try {
      const payload = await exportAccount(apiOrigin, accessToken);
      const blob = new Blob([JSON.stringify(payload, null, 2)], {
        type: "application/json",
      });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "fitcheck-export.json";
      link.click();
      URL.revokeObjectURL(url);
      setMessage("Export downloaded.");
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Could not export your data.",
      );
    } finally {
      setPending(false);
    }
  }

  async function removeAccount() {
    if (
      !window.confirm(
        "Delete this account, wardrobe photos, outfits, and saved profile data?",
      )
    ) {
      return;
    }
    setPending(true);
    setMessage("");
    try {
      await deleteAccount(apiOrigin, accessToken);
      const supabase = createClient();
      await supabase.auth.signOut();
      router.replace("/");
      router.refresh();
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Account deletion failed.",
      );
      setPending(false);
    }
  }

  return (
    <div className="grid gap-8">
      <form
        className="grid gap-4 rounded-2xl border border-border bg-card p-6"
        onSubmit={(event) => {
          event.preventDefault();
          void save();
        }}
      >
        <div>
          <h2 className="font-serif text-3xl">Profile</h2>
          <p className="mt-2 text-sm text-muted-foreground">
            These details help weather and later outfit suggestions.
          </p>
        </div>
        <label className="text-sm" htmlFor="display-name">
          Display name
        </label>
        <Input
          id="display-name"
          value={displayName}
          onChange={(event) => setDisplayName(event.target.value)}
        />
        <label className="text-sm" htmlFor="city">
          City
        </label>
        <Input
          id="city"
          value={city}
          onChange={(event) => setCity(event.target.value)}
        />
        <fieldset>
          <legend className="text-sm">Aesthetics</legend>
          <div className="mt-3 flex flex-wrap gap-2">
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
        <label className="text-sm" htmlFor="settings-colors">
          Favorite colors
        </label>
        <Input
          id="settings-colors"
          value={colors}
          onChange={(event) => setColors(event.target.value)}
        />
        <fieldset>
          <legend className="text-sm">Fits</legend>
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
        <fieldset>
          <legend className="text-sm">Occasions</legend>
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
        <label className="text-sm" htmlFor="settings-goals">
          Styling goals
        </label>
        <Input
          id="settings-goals"
          value={goals}
          onChange={(event) => setGoals(event.target.value)}
        />
        <Button type="submit" disabled={pending}>
          {pending ? "Saving…" : "Save changes"}
        </Button>
      </form>
      <div className="flex flex-wrap gap-3 rounded-2xl border border-border bg-card p-6">
        <Button
          type="button"
          variant="ghost"
          disabled={pending}
          onClick={() => void downloadExport()}
        >
          Export data
        </Button>
        <Button type="button" variant="ghost" onClick={() => void logout()}>
          Log out
        </Button>
        <Button type="button" variant="ghost" onClick={() => void removeAccount()}>
          Delete account
        </Button>
      </div>
      {message && (
        <p className="text-sm" role="status">
          {message}
        </p>
      )}
    </div>
  );
}
