import type { Metadata } from "next";
import Link from "next/link";

import { TodayPanel } from "@/components/outfits/today-panel";
import { Button } from "@/components/ui/button";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { getProfile } from "@/services/profile";
import { listWardrobe } from "@/services/wardrobe";

export const metadata: Metadata = { title: "Home" };

export default async function AppHomePage() {
  const { accessToken } = await requireUser();
  const profile = await getProfile(apiOrigin, accessToken);
  const name = profile.display_name ?? "there";
  const wardrobe = profile.email_verified
    ? await listWardrobe(apiOrigin, accessToken, {}).catch(() => null)
    : null;

  return (
    <main className="mx-auto max-w-6xl px-6 py-16">
      <h1 className="font-serif text-4xl">Hello, {name}.</h1>
      <p className="mt-4 max-w-2xl text-muted-foreground">
        Start with the clothes you already own. Recommendations use that
        wardrobe, plus weather when a city is saved.
      </p>
      <p className="mt-3 text-sm">
        <Link href="/app/settings" className="underline-offset-4 hover:underline">
          View your account
        </Link>
      </p>
      {!profile.email_verified && (
        <p className="mt-6 text-sm text-muted-foreground">
          Verify your email before wardrobe tools can be used.
        </p>
      )}
      {!profile.onboarding_completed && !profile.onboarding_skipped && (
        <Button asChild className="mt-8">
          <Link href="/onboarding">Finish onboarding</Link>
        </Button>
      )}

      {profile.email_verified && wardrobe && wardrobe.items.length === 0 && (
        <section className="mt-12 border border-border bg-card px-6 py-12">
          <h2 className="font-serif text-3xl">Your wardrobe is empty.</h2>
          <p className="mt-4 max-w-xl text-muted-foreground">
            Add a few photos of clothes you already wear. You do not need to
            photograph everything first.
          </p>
          <Button asChild className="mt-6">
            <Link href="/app/wardrobe">Add clothing</Link>
          </Button>
        </section>
      )}

      {profile.email_verified && wardrobe && wardrobe.items.length > 0 && (
        <TodayPanel apiOrigin={apiOrigin} accessToken={accessToken} />
      )}

      {wardrobe && wardrobe.items.length > 0 && (
        <section className="mt-12">
          <div className="flex items-end justify-between gap-4">
            <h2 className="font-serif text-3xl">Wardrobe</h2>
            <Link href="/app/wardrobe" className="text-sm">
              See all
            </Link>
          </div>
          <ul className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {wardrobe.items.slice(0, 4).map((item) => (
              <li key={item.id}>
                <Link href={`/app/wardrobe/${item.id}`}>
                  {item.image_url ? (
                    // Signed URLs are short-lived and issued by FastAPI.
                    // eslint-disable-next-line @next/next/no-img-element
                    <img
                      src={item.image_url}
                      alt={item.name ?? "Clothing item"}
                      className="aspect-[4/5] w-full object-cover"
                      loading="lazy"
                      decoding="async"
                    />
                  ) : (
                    <div className="aspect-[4/5] border border-border bg-card" />
                  )}
                  <p className="mt-3">{item.name ?? "Untitled item"}</p>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}
