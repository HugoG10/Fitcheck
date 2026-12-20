import type { Metadata } from "next";

export const metadata: Metadata = { title: "AI Stylist" };

export default function StylistPage() {
  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <h1 className="font-serif text-4xl">AI Stylist</h1>
      <p className="mt-4 text-muted-foreground">
        Outfit generation starts in the next phase. Your wardrobe stays
        available now.
      </p>
    </main>
  );
}
