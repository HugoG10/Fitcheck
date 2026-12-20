import type { Metadata } from "next";

export const metadata: Metadata = { title: "Lookbook" };

export default function LookbookPage() {
  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <h1 className="font-serif text-4xl">Lookbook</h1>
      <p className="mt-4 text-muted-foreground">
        Saved outfits start in the next phase.
      </p>
    </main>
  );
}
