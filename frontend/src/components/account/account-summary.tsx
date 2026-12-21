import type { ProfileResponse } from "@/services/profile";

function valueOrDash(value: string | null | undefined): string {
  return value?.trim() ? value : "Not saved yet";
}

function listOrDash(values: string[]): string {
  return values.length > 0 ? values.join(", ") : "Not saved yet";
}

export function AccountSummary({ profile }: { profile: ProfileResponse }) {
  const rows = [
    ["Email", profile.email ?? "Not available"],
    ["Email status", profile.email_verified ? "Confirmed" : "Waiting for confirmation"],
    ["Display name", valueOrDash(profile.display_name)],
    ["City", valueOrDash(profile.city)],
    ["Aesthetics", listOrDash(profile.preferences.aesthetics)],
    ["Favorite colors", listOrDash(profile.preferences.favorite_colors)],
    ["Fits", listOrDash(profile.preferences.preferred_fits)],
    ["Occasions", listOrDash(profile.preferences.typical_occasions)],
    ["Styling goals", valueOrDash(profile.preferences.styling_goals)],
  ];

  return (
    <section className="rounded-2xl border border-border bg-card p-6">
      <h2 className="font-serif text-3xl">Account details</h2>
      <p className="mt-3 text-sm text-muted-foreground">
        This is what FitCheck currently has for your sign-in and profile.
      </p>
      <dl className="mt-6 divide-y divide-border">
        {rows.map(([label, value]) => (
          <div key={label} className="grid gap-1 py-4 sm:grid-cols-[10rem_1fr] sm:gap-6">
            <dt className="text-sm text-muted-foreground">{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
