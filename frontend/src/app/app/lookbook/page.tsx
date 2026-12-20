import type { Metadata } from "next";
import Link from "next/link";

import { OutfitCollage } from "@/components/outfits/outfit-collage";
import { Button } from "@/components/ui/button";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { listOutfits } from "@/services/outfits";
import { getProfile } from "@/services/profile";

export const metadata: Metadata = { title: "Lookbook" };

export default async function LookbookPage() {
  const { accessToken } = await requireUser();
  const profile = await getProfile(apiOrigin, accessToken);

  if (!profile.email_verified) {
    return (
      <main className="mx-auto max-w-6xl px-6 py-16">
        <h1 className="font-serif text-4xl">Lookbook</h1>
        <p className="mt-4 text-muted-foreground">
          Verify your email before saving outfits.
        </p>
      </main>
    );
  }

  const lookbook = await listOutfits(apiOrigin, accessToken);

  return (
    <main className="mx-auto max-w-6xl px-6 py-16">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-serif text-4xl">Lookbook</h1>
          <p className="mt-4 max-w-2xl text-muted-foreground">
            Saved outfits stay here. You can rename, favorite, rate, or delete
            them.
          </p>
        </div>
        <Button asChild>
          <Link href="/app/lookbook/new">Create outfit</Link>
        </Button>
      </div>
      {lookbook.items.length === 0 ? (
        <p className="mt-10 text-muted-foreground">
          No saved outfits yet. Generate one with the stylist, or build one from
          your wardrobe.
        </p>
      ) : (
        <ul className="mt-10 grid gap-8 lg:grid-cols-2">
          {lookbook.items.map((outfit) => (
            <li key={outfit.id} className="border border-border px-5 py-5">
              <Link href={`/app/lookbook/${outfit.id}`}>
                <p className="text-sm text-muted-foreground">
                  {outfit.favorite ? "Favorite" : outfit.source}
                </p>
                <h2 className="mt-2 font-serif text-3xl">
                  {outfit.name ?? "Untitled outfit"}
                </h2>
                <div className="mt-4">
                  <OutfitCollage items={outfit.items} />
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
