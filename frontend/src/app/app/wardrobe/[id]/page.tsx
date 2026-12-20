import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { ItemEditor } from "@/components/wardrobe/item-editor";
import { apiOrigin } from "@/lib/config";
import { requireUser } from "@/lib/session";
import { getWardrobeItem } from "@/services/wardrobe";

export const metadata: Metadata = { title: "Clothing item" };

export default async function WardrobeItemPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { accessToken } = await requireUser();
  const { id } = await params;
  let item;
  try {
    item = await getWardrobeItem(apiOrigin, accessToken, id);
  } catch {
    notFound();
  }

  return (
    <main className="mx-auto grid max-w-6xl gap-10 px-6 py-16 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
      <div>
        {item.image_url ? (
          // Signed URLs are short-lived and issued by FastAPI.
          // eslint-disable-next-line @next/next/no-img-element
          <img
            decoding="async"
            src={item.image_url}
            alt={item.name ?? "Clothing item"}
            className="aspect-[4/5] w-full object-cover"
          />
        ) : (
          <div className="flex aspect-[4/5] items-center justify-center border border-border bg-card text-sm text-muted-foreground">
            Image unavailable
          </div>
        )}
      </div>
      <div>
        <p className="text-sm text-muted-foreground">
          {item.classification_status === "ready"
            ? "Classified"
            : item.classification_status === "manual"
              ? "Edited by you"
              : item.classification_status === "failed"
                ? "Classification needs another try"
                : "Waiting for classification"}
        </p>
        <h1 className="mt-3 font-serif text-4xl">
          {item.name ?? "Untitled item"}
        </h1>
        <ItemEditor
          apiOrigin={apiOrigin}
          accessToken={accessToken}
          item={item}
        />
      </div>
    </main>
  );
}
