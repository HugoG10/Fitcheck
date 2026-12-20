import type { Metadata } from "next";

import { ManualOutfitForm } from "@/components/outfits/manual-outfit-form";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { listWardrobe } from "@/services/wardrobe";

export const metadata: Metadata = { title: "Create outfit" };

export default async function NewOutfitPage() {
  const { accessToken } = await requireUser();
  const wardrobe = await listWardrobe(apiOrigin, accessToken, { limit: 100 });

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <h1 className="font-serif text-4xl">Create outfit</h1>
      <p className="mt-4 text-muted-foreground">
        Choose clothes you already own. FitCheck does not add garments you have
        not uploaded.
      </p>
      {wardrobe.items.length === 0 ? (
        <p className="mt-8 text-muted-foreground">
          Add clothing to your wardrobe before creating an outfit.
        </p>
      ) : (
        <ManualOutfitForm
          apiOrigin={apiOrigin}
          accessToken={accessToken}
          wardrobe={wardrobe.items}
        />
      )}
    </main>
  );
}
