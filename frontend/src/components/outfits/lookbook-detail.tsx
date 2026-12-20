"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { OutfitCollage } from "@/components/outfits/outfit-collage";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  deleteOutfit,
  saveOutfitFeedback,
  updateOutfit,
  type OutfitRecord,
} from "@/services/outfits";

export function LookbookDetail({
  apiOrigin,
  accessToken,
  outfit,
}: {
  apiOrigin: string;
  accessToken: string;
  outfit: OutfitRecord;
}) {
  const router = useRouter();
  const [name, setName] = useState(outfit.name ?? "");
  const [favorite, setFavorite] = useState(outfit.favorite);
  const [rating, setRating] = useState(outfit.feedback?.rating ?? 0);
  const [message, setMessage] = useState("");
  const [pending, setPending] = useState(false);

  async function saveName() {
    setPending(true);
    try {
      await updateOutfit(apiOrigin, accessToken, outfit.id, {
        name: name.trim() || null,
        favorite,
      });
      setMessage("Outfit updated.");
      router.refresh();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not update that outfit.");
    } finally {
      setPending(false);
    }
  }

  async function rate(value: number) {
    setPending(true);
    try {
      await saveOutfitFeedback(apiOrigin, accessToken, outfit.id, {
        liked: outfit.feedback?.liked ?? null,
        rating: value,
      });
      setRating(value);
      setMessage("Rating saved.");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not save that rating.");
    } finally {
      setPending(false);
    }
  }

  async function remove() {
    setPending(true);
    try {
      await deleteOutfit(apiOrigin, accessToken, outfit.id);
      router.push("/app/lookbook");
      router.refresh();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not delete that outfit.");
      setPending(false);
    }
  }

  return (
    <div className="mt-8 space-y-6">
      <OutfitCollage items={outfit.items} />
      {outfit.explanation && (
        <p className="text-muted-foreground">{outfit.explanation}</p>
      )}
      <label className="block text-sm" htmlFor="outfit-name">
        Name
        <Input
          id="outfit-name"
          className="mt-2"
          value={name}
          onChange={(event) => setName(event.target.value)}
        />
      </label>
      <label className="flex items-center gap-2 text-sm">
        <input
          type="checkbox"
          checked={favorite}
          onChange={(event) => setFavorite(event.target.checked)}
        />
        Favorite
      </label>
      <div>
        <p className="text-sm">Rating</p>
        <div className="mt-2 flex gap-2">
          {[1, 2, 3, 4, 5].map((value) => (
            <Button
              key={value}
              type="button"
              variant={rating === value ? "default" : "ghost"}
              onClick={() => void rate(value)}
              disabled={pending}
            >
              {value}
            </Button>
          ))}
        </div>
      </div>
      <div className="flex flex-wrap gap-3">
        <Button type="button" onClick={() => void saveName()} disabled={pending}>
          Save changes
        </Button>
        <Button type="button" variant="ghost" onClick={() => void remove()} disabled={pending}>
          Delete
        </Button>
      </div>
      {message && <p className="text-sm text-muted-foreground">{message}</p>}
    </div>
  );
}
