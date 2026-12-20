"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { createOutfit } from "@/services/outfits";
import type { WardrobeItem } from "@/services/wardrobe";

export function ManualOutfitForm({
  apiOrigin,
  accessToken,
  wardrobe,
}: {
  apiOrigin: string;
  accessToken: string;
  wardrobe: WardrobeItem[];
}) {
  const router = useRouter();
  const [name, setName] = useState("");
  const [selected, setSelected] = useState<string[]>([]);
  const [message, setMessage] = useState("");
  const [pending, setPending] = useState(false);

  function toggle(itemId: string) {
    setSelected((current) =>
      current.includes(itemId)
        ? current.filter((value) => value !== itemId)
        : [...current, itemId],
    );
  }

  async function save() {
    if (selected.length === 0) {
      setMessage("Choose at least one clothing item.");
      return;
    }
    setPending(true);
    try {
      const outfit = await createOutfit(apiOrigin, accessToken, {
        name: name.trim() || null,
        source: "manual",
        item_ids: selected,
      });
      router.push(`/app/lookbook/${outfit.id}`);
      router.refresh();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not save that outfit.");
      setPending(false);
    }
  }

  return (
    <form
      className="mt-8 space-y-6"
      onSubmit={(event) => {
        event.preventDefault();
        void save();
      }}
    >
      <label className="block text-sm" htmlFor="manual-name">
        Name
        <Input
          id="manual-name"
          className="mt-2"
          value={name}
          onChange={(event) => setName(event.target.value)}
        />
      </label>
      <fieldset>
        <legend className="text-sm">Clothes</legend>
        <ul className="mt-4 grid gap-4 sm:grid-cols-2">
          {wardrobe.map((item) => (
            <li key={item.id}>
              <label className="flex items-start gap-3 text-sm">
                <input
                  type="checkbox"
                  className="mt-1"
                  checked={selected.includes(item.id)}
                  onChange={() => toggle(item.id)}
                />
                <span>
                  {item.image_url ? (
                    // Signed URLs are short-lived and issued by FastAPI.
                    // eslint-disable-next-line @next/next/no-img-element
                    <img
                      src={item.image_url}
                      alt=""
                      className="mb-2 aspect-[4/5] w-28 object-cover"
                      loading="lazy"
                      decoding="async"
                    />
                  ) : null}
                  {item.name ?? "Untitled item"}
                </span>
              </label>
            </li>
          ))}
        </ul>
      </fieldset>
      <Button type="submit" disabled={pending}>
        Save outfit
      </Button>
      {message && <p className="text-sm text-muted-foreground">{message}</p>}
    </form>
  );
}
