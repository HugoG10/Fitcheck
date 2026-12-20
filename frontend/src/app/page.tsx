import Link from "next/link";

import { AnalyticsProvider } from "@/components/analytics-provider";
import { SiteFooter } from "@/components/landing/site-footer";
import { SiteHeader } from "@/components/landing/site-header";
import { Button } from "@/components/ui/button";
import { WaitlistForm } from "@/components/waitlist-form";
import { apiOrigin } from "@/lib/config";

const features = [
  {
    title: "Digital wardrobe",
    body: "Keep the clothes you already own in one private place.",
  },
  {
    title: "AI personal stylist",
    body: "Ask for outfits built only from items in your wardrobe.",
  },
  {
    title: "Personalized recommendations",
    body: "Get combinations that match the occasion and the clothes on hand.",
  },
  {
    title: "Weather-based styling",
    body: "Use a city you enter. Location permission is optional.",
  },
  {
    title: "Personal lookbook",
    body: "Save, rename, and rate outfits you want to wear again.",
  },
];

const faqs = [
  {
    q: "What does FitCheck do?",
    a: "FitCheck helps you dress better with clothes you already own.",
  },
  {
    q: "Do I need to buy new clothes?",
    a: "No. Recommendations are meant to use your existing wardrobe.",
  },
  {
    q: "When can I create an account?",
    a: "You can create an account with email and password. The waitlist remains available if you want a note later.",
  },
  {
    q: "Will my clothing photos be public?",
    a: "No. Wardrobe images are private. Classification, when it ships, will send photos to an AI provider and that will be disclosed in the privacy policy.",
  },
];

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

function first(value: string | string[] | undefined): string | undefined {
  return typeof value === "string" && value ? value : undefined;
}

export default async function Home({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const params = await searchParams;
  const utm = {
    utm_source: first(params.utm_source),
    utm_medium: first(params.utm_medium),
    utm_campaign: first(params.utm_campaign),
  };

  return (
    <div className="min-h-svh">
      <AnalyticsProvider utm={utm} />
      <SiteHeader />
      <main>
        <section className="mx-auto grid max-w-6xl gap-10 px-6 py-16 sm:px-10 lg:grid-cols-[1.1fr_0.9fr] lg:items-center lg:py-24">
          <div>
            <p className="text-xs font-medium tracking-[0.2em] uppercase">
              Early access
            </p>
            <h1 className="mt-5 font-serif text-[clamp(2.6rem,8vw,5.4rem)] leading-[0.95] tracking-[-0.05em]">
              Your wardrobe. Reimagined.
            </h1>
            <p className="mt-6 max-w-xl text-lg text-muted-foreground">
              Discover personalized outfits using the clothes you already own.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Button asChild>
                <Link href="/#waitlist">Get early access</Link>
              </Button>
              <Button asChild variant="ghost">
                <Link href="/#how-it-works">See how it works</Link>
              </Button>
            </div>
          </div>
          <div className="rounded-md border border-border bg-card p-6">
            <p className="text-xs tracking-[0.18em] text-muted-foreground uppercase">
              Demonstration
            </p>
            <h2 className="mt-3 font-serif text-3xl">A closet, not a catalog</h2>
            <ul className="mt-6 grid gap-3 sm:grid-cols-2">
              {["Ivory shirt", "Black jeans", "Wool coat", "White sneakers"].map(
                (item) => (
                  <li
                    key={item}
                    className="border border-border bg-background px-4 py-8 text-sm"
                  >
                    {item}
                  </li>
                ),
              )}
            </ul>
            <p className="mt-4 text-sm text-muted-foreground">
              Demonstration wardrobe and outfit cards. Not customer data.
            </p>
          </div>
        </section>

        <section className="border-y border-border bg-card">
          <div className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
            <h2 className="font-serif text-4xl tracking-[-0.04em]">
              A closet full of clothes, and nothing to wear.
            </h2>
            <p className="mt-5 max-w-2xl text-muted-foreground">
              FitCheck is for people who repeat the same outfits, buy pieces they
              cannot style, and want a clearer way to use what they already own.
            </p>
          </div>
        </section>

        <section id="how-it-works" className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
          <h2 className="font-serif text-4xl tracking-[-0.04em]">How it works</h2>
          <ol className="mt-10 grid gap-8 md:grid-cols-3">
            {[
              "Upload your clothes.",
              "Discover personalized outfits.",
              "Dress with confidence.",
            ].map((step, index) => (
              <li key={step}>
                <p className="text-sm text-muted-foreground">0{index + 1}</p>
                <p className="mt-3 text-xl">{step}</p>
              </li>
            ))}
          </ol>
        </section>

        <section id="features" className="border-y border-border bg-card">
          <div className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
            <h2 className="font-serif text-4xl tracking-[-0.04em]">Features</h2>
            <div className="mt-10 grid gap-6 md:grid-cols-2">
              {features.map((feature) => (
                <article key={feature.title} className="border border-border bg-background p-6">
                  <h3 className="text-xl">{feature.title}</h3>
                  <p className="mt-3 text-muted-foreground">{feature.body}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
          <p className="text-xs tracking-[0.18em] text-muted-foreground uppercase">
            Demonstration
          </p>
          <h2 className="mt-3 font-serif text-4xl tracking-[-0.04em]">
            Outfit example
          </h2>
          <div className="mt-8 grid gap-4 md:grid-cols-3">
            {["Ivory shirt", "Black jeans", "White sneakers"].map((item) => (
              <div key={item} className="border border-border bg-card px-4 py-12">
                {item}
              </div>
            ))}
          </div>
          <p className="mt-4 text-sm text-muted-foreground">
            Demonstration outfit made from labeled sample garments. Not a live
            recommendation.
          </p>
        </section>

        <section id="waitlist" className="border-y border-border bg-card">
          <div className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
            <h2 className="font-serif text-4xl tracking-[-0.04em]">
              Get early access
            </h2>
            <p className="mt-4 max-w-xl text-muted-foreground">
              Leave an email for the waitlist. FitCheck stores it in the waitlist
              database. Creating an account is separate.
            </p>
            <WaitlistForm apiOrigin={apiOrigin} />
          </div>
        </section>

        <section id="faq" className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
          <h2 className="font-serif text-4xl tracking-[-0.04em]">FAQ</h2>
          <dl className="mt-10 grid gap-8">
            {faqs.map((item) => (
              <div key={item.q}>
                <dt className="text-xl">{item.q}</dt>
                <dd className="mt-2 max-w-3xl text-muted-foreground">{item.a}</dd>
              </div>
            ))}
          </dl>
        </section>
      </main>
      <SiteFooter />
    </div>
  );
}
