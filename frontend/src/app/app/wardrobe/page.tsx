import type { Metadata } from "next";
import Link from "next/link";

import { UploadPanel } from "@/components/wardrobe/upload-panel";
import { WardrobeFilters } from "@/components/wardrobe/wardrobe-filters";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { getProfile } from "@/services/profile";
import { listWardrobe } from "@/services/wardrobe";

export const metadata: Metadata = { title: "Wardrobe" };

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

export default async function WardrobePage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const { accessToken } = await requireUser();
  const profile = await getProfile(apiOrigin, accessToken);
  const params = await searchParams;
  const query = {
    q: single(params.q),
    category: single(params.category),
    color: single(params.color),
    style: single(params.style),
    season: single(params.season),
  };

  if (!profile.email_verified) {
    return (
      <main className="mx-auto max-w-6xl px-6 py-16">
        <h1 className="font-serif text-4xl">Wardrobe</h1>
        <p className="mt-4 text-muted-foreground">
          Verify your email before adding clothing photos.
        </p>
      </main>
    );
  }

  const wardrobe = await listWardrobe(apiOrigin, accessToken, query);

  return (
    <main className="mx-auto max-w-6xl px-6 py-16">
      <h1 className="font-serif text-4xl">Wardrobe</h1>
      <p className="mt-4 max-w-2xl text-muted-foreground">
        Upload clothes you already own. Classification is a suggestion you can
        edit.
      </p>
      <UploadPanel apiOrigin={apiOrigin} accessToken={accessToken} />
      <WardrobeFilters query={query} />
      {wardrobe.items.length === 0 ? (
        <p className="mt-10 text-muted-foreground">
          No clothing matches this view yet. Add a few photos to start.
        </p>
      ) : (
        <ul className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {wardrobe.items.map((item) => (
            <li key={item.id}>
              <Link href={`/app/wardrobe/${item.id}`} className="block">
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
                  <div className="flex aspect-[4/5] items-center justify-center border border-border bg-card text-sm text-muted-foreground">
                    Image unavailable
                  </div>
                )}
                <p className="mt-3 text-lg">{item.name ?? "Untitled item"}</p>
                <p className="text-sm text-muted-foreground">
                  {[item.category, item.primary_color, item.style]
                    .filter(Boolean)
                    .join(" · ") || "Details pending"}
                </p>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}

function single(value: string | string[] | undefined): string | undefined {
  return typeof value === "string" && value.trim() ? value : undefined;
}
