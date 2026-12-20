import type { WardrobeItem } from "@/services/wardrobe";

export function OutfitCollage({ items }: { items: WardrobeItem[] }) {
  return (
    <ul className="grid grid-cols-2 gap-2 sm:grid-cols-3">
      {items.map((item) => (
        <li key={item.id} className="border border-border bg-card">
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
            <div className="flex aspect-[4/5] items-center justify-center text-sm text-muted-foreground">
              Image unavailable
            </div>
          )}
          <p className="px-2 py-2 text-sm">{item.name ?? "Untitled item"}</p>
        </li>
      ))}
    </ul>
  );
}
