import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { LookbookDetail } from "@/components/outfits/lookbook-detail";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { getOutfit } from "@/services/outfits";

export const metadata: Metadata = { title: "Outfit" };

export default async function OutfitPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { accessToken } = await requireUser();
  const { id } = await params;
  const outfit = await getOutfit(apiOrigin, accessToken, id).catch(() => null);
  if (!outfit) {
    notFound();
  }

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <p className="text-sm text-muted-foreground">{outfit.source}</p>
      <h1 className="mt-2 font-serif text-4xl">
        {outfit.name ?? "Untitled outfit"}
      </h1>
      <LookbookDetail
        apiOrigin={apiOrigin}
        accessToken={accessToken}
        outfit={outfit}
      />
    </main>
  );
}
