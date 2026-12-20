"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { categories, formalities, seasons } from "@/lib/wardrobe-options";
import {
  classifyWardrobeItem,
  deleteWardrobeItem,
  updateWardrobeItem,
  type WardrobeItem,
} from "@/services/wardrobe";

export function ItemEditor({
  apiOrigin,
  accessToken,
  item,
}: {
  apiOrigin: string;
  accessToken: string;
  item: WardrobeItem;
}) {
  const router = useRouter();
  const suggestions = item.classification_suggestions;
  const [name, setName] = useState(item.name ?? "");
  const [category, setCategory] = useState(item.category ?? suggestions.category ?? "");
  const [subcategory, setSubcategory] = useState(
    item.subcategory ?? suggestions.subcategory ?? "",
  );
  const [color, setColor] = useState(
    item.primary_color ?? suggestions.primary_color ?? "",
  );
  const [style, setStyle] = useState(item.style ?? suggestions.style ?? "");
  const [material, setMaterial] = useState(item.material ?? suggestions.material ?? "");
  const [pattern, setPattern] = useState(item.pattern ?? suggestions.pattern ?? "");
  const [formality, setFormality] = useState(
    item.formality ?? suggestions.formality ?? "",
  );
  const [selectedSeasons, setSelectedSeasons] = useState(
    item.seasons.length > 0 ? item.seasons : suggestions.seasons,
  );
  const [favorite, setFavorite] = useState(item.favorite);
  const [message, setMessage] = useState("");
  const [pending, setPending] = useState(false);

  async function save() {
    setPending(true);
    setMessage("");
    try {
      await updateWardrobeItem(apiOrigin, accessToken, item.id, {
        name: name.trim() || null,
        category: category || null,
        subcategory: subcategory.trim() || null,
        primary_color: color.trim() || null,
        style: style.trim() || null,
        material: material.trim() || null,
        pattern: pattern.trim() || null,
        formality: formality || null,
        seasons: selectedSeasons,
        favorite,
      });
      setMessage("Saved.");
      router.refresh();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not save.");
    } finally {
      setPending(false);
    }
  }

  async function classify() {
    setPending(true);
    setMessage("");
    try {
      await classifyWardrobeItem(apiOrigin, accessToken, item.id);
      router.refresh();
    } catch (error) {
      setMessage(
        error instanceof Error ? error.message : "Classification failed.",
      );
    } finally {
      setPending(false);
    }
  }

  async function remove() {
    if (!window.confirm("Delete this clothing item?")) {
      return;
    }
    setPending(true);
    try {
      await deleteWardrobeItem(apiOrigin, accessToken, item.id);
      router.replace("/app/wardrobe");
      router.refresh();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not delete.");
      setPending(false);
    }
  }

  return (
    <form
      className="mt-8 grid gap-4"
      onSubmit={(event) => {
        event.preventDefault();
        void save();
      }}
    >
      {suggestions.uncertain_fields.length > 0 && (
        <p className="text-sm text-muted-foreground">
          Some classification fields are suggestions:{" "}
          {suggestions.uncertain_fields.join(", ")}. Edit anything that looks
          wrong.
        </p>
      )}
      <label className="text-sm" htmlFor="item-name">
        Name
      </label>
      <Input id="item-name" value={name} onChange={(event) => setName(event.target.value)} />
      <label className="text-sm" htmlFor="item-category">
        Category
      </label>
      <select
        id="item-category"
        className="min-h-11 rounded-md border border-border bg-card px-3 text-sm"
        value={category}
        onChange={(event) => setCategory(event.target.value)}
      >
        <option value="">Not set</option>
        {categories.map((entry) => (
          <option key={entry.id} value={entry.id}>
            {entry.label}
          </option>
        ))}
      </select>
      <label className="text-sm" htmlFor="item-subcategory">
        Subcategory
      </label>
      <Input
        id="item-subcategory"
        value={subcategory}
        onChange={(event) => setSubcategory(event.target.value)}
      />
      <label className="text-sm" htmlFor="item-color">
        Primary color
      </label>
      <Input id="item-color" value={color} onChange={(event) => setColor(event.target.value)} />
      <label className="text-sm" htmlFor="item-style">
        Style
      </label>
      <Input id="item-style" value={style} onChange={(event) => setStyle(event.target.value)} />
      <label className="text-sm" htmlFor="item-material">
        Material
      </label>
      <Input
        id="item-material"
        value={material}
        onChange={(event) => setMaterial(event.target.value)}
      />
      <label className="text-sm" htmlFor="item-pattern">
        Pattern
      </label>
      <Input
        id="item-pattern"
        value={pattern}
        onChange={(event) => setPattern(event.target.value)}
      />
      <label className="text-sm" htmlFor="item-formality">
        Formality
      </label>
      <select
        id="item-formality"
        className="min-h-11 rounded-md border border-border bg-card px-3 text-sm"
        value={formality}
        onChange={(event) => setFormality(event.target.value)}
      >
        <option value="">Not set</option>
        {formalities.map((entry) => (
          <option key={entry.id} value={entry.id}>
            {entry.label}
          </option>
        ))}
      </select>
      <fieldset>
        <legend className="text-sm">Seasons</legend>
        <div className="mt-3 flex flex-wrap gap-2">
          {seasons.map((entry) => (
            <button
              key={entry.id}
              type="button"
              className={`min-h-11 rounded-md border px-4 text-sm ${
                selectedSeasons.includes(entry.id)
                  ? "border-foreground bg-foreground text-card"
                  : "border-border bg-card"
              }`}
              aria-pressed={selectedSeasons.includes(entry.id)}
              onClick={() =>
                setSelectedSeasons((current) =>
                  current.includes(entry.id)
                    ? current.filter((value) => value !== entry.id)
                    : [...current, entry.id],
                )
              }
            >
              {entry.label}
            </button>
          ))}
        </div>
      </fieldset>
      <label className="flex items-center gap-3 text-sm">
        <input
          type="checkbox"
          checked={favorite}
          onChange={(event) => setFavorite(event.target.checked)}
        />
        Favorite
      </label>
      <div className="flex flex-wrap gap-3">
        <Button type="submit" disabled={pending}>
          {pending ? "Saving…" : "Save changes"}
        </Button>
        <Button type="button" variant="ghost" disabled={pending} onClick={() => void classify()}>
          Classify again
        </Button>
        <Button type="button" variant="ghost" disabled={pending} onClick={() => void remove()}>
          Delete
        </Button>
      </div>
      {message && (
        <p className="text-sm" role="status">
          {message}
        </p>
      )}
    </form>
  );
}
