import Link from "next/link";

import { AnalyticsProvider } from "@/components/analytics-provider";
import { FaqList } from "@/components/landing/faq-list";
import { SiteFooter } from "@/components/landing/site-footer";
import { SiteHeader } from "@/components/landing/site-header";
import { Reveal } from "@/components/motion/reveal";
import { Button } from "@/components/ui/button";
import { WaitlistForm } from "@/components/waitlist-form";
import { apiOrigin } from "@/lib/config";
import { createClient } from "@/lib/supabase/server";
import { isSupabaseConfigured } from "@/lib/supabase/env";

const features = [
  {
    title: "Digital wardrobe",
    body: "Keep the clothes you already own in one private place, with photos that stay yours.",
  },
  {
    title: "Outfits from your closet",
    body: "Ask for combinations built only from items you uploaded, matched to the occasion.",
  },
  {
    title: "Weather when you want it",
    body: "Save a city for a forecast. Location permission stays optional.",
  },
  {
    title: "A personal lookbook",
    body: "Save, rename, and rate outfits you want to wear again.",
  },
];

const faqs = [
  {
    q: "What does FitCheck do?",
    a: "FitCheck helps you dress with clothes you already own. You upload pieces from your wardrobe, then get outfit ideas made from those pieces.",
  },
  {
    q: "Do I need to buy new clothes?",
    a: "No. Recommendations are meant to use your existing wardrobe.",
  },
  {
    q: "How do I create an account?",
    a: "Create an account with email and password, then confirm the email. After that you can open your account, save preferences, and add clothes.",
  },
  {
    q: "What can I see in my account?",
    a: "Your account shows the email you signed in with, whether that email is confirmed, and the profile details you save, including display name, city, and style preferences.",
  },
  {
    q: "Will my clothing photos be public?",
    a: "No. Wardrobe images are private. Classification can send a photo to an AI provider so FitCheck can suggest category and color. You can edit every suggested field.",
  },
  {
    q: "Does FitCheck need my location?",
    a: "No. You can type a city for weather. Browser location is used only if you choose that action, and it is not stored.",
  },
  {
    q: "Can I leave the waitlist and still create an account?",
    a: "Yes. The waitlist only stores an email for early-access notes. Creating an account is separate.",
  },
  {
    q: "Can I export or delete my data?",
    a: "Yes. From your account you can download an export and delete the account, including stored wardrobe photos.",
  },
];

type SearchParams = Promise<Record<string, string | string[] | undefined>>;

function first(value: string | string[] | undefined): string | undefined {
  return typeof value === "string" && value ? value : undefined;
}

async function signedIn(): Promise<boolean> {
  if (!isSupabaseConfigured()) {
    return false;
  }
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  return Boolean(user);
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
  const account = await signedIn();

  return (
    <div className="min-h-svh">
      <AnalyticsProvider utm={utm} />
      <SiteHeader />
      <main>
        <section className="mx-auto grid max-w-6xl gap-12 px-6 py-16 sm:px-10 lg:grid-cols-[1.05fr_0.95fr] lg:items-center lg:py-24">
          <div className="hero-enter">
            <p className="text-xs font-medium tracking-[0.2em] uppercase">
              Early access
            </p>
            <h1 className="mt-5 font-serif text-[clamp(2.6rem,8vw,5.4rem)] leading-[0.95] tracking-[-0.05em]">
              Your wardrobe. Reimagined.
            </h1>
            <p className="mt-6 max-w-xl text-lg text-muted-foreground">
              FitCheck turns the clothes you already own into outfits you can
              actually wear, with a private wardrobe, a lookbook, and weather
              when you want it.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Button asChild>
                <Link href={account ? "/app/settings" : "/register"}>
                  {account ? "Open your account" : "Create your account"}
                </Link>
              </Button>
              <Button asChild variant="ghost">
                <Link href={account ? "/app" : "/#how-it-works"}>
                  {account ? "Go to wardrobe" : "See how it works"}
                </Link>
              </Button>
            </div>
            {!account && (
              <p className="mt-5 text-sm text-muted-foreground">
                Prefer a note first?{" "}
                <Link href="/#waitlist" className="text-foreground underline-offset-4 hover:underline">
                  Join the waitlist
                </Link>
                .
              </p>
            )}
          </div>
          <div className="hero-enter-late rounded-2xl border border-border bg-card p-6 shadow-[0_24px_60px_rgb(23_23_23_/_0.05)]">
            <p className="text-xs tracking-[0.18em] text-muted-foreground uppercase">
              Demonstration
            </p>
            <h2 className="mt-3 font-serif text-3xl">A closet, not a catalog</h2>
            <ul className="mt-6 grid gap-3 sm:grid-cols-2">
              {["Ivory shirt", "Black jeans", "Wool coat", "White sneakers"].map(
                (item) => (
                  <li
                    key={item}
                    className="rounded-xl border border-border bg-background px-4 py-8 text-sm"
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
          <Reveal className="mx-auto grid max-w-6xl gap-8 px-6 py-14 sm:px-10 md:grid-cols-3">
            {[
              ["Private by default", "Wardrobe photos stay tied to your account."],
              ["Built from what you own", "Outfit ideas use pieces you uploaded."],
              ["Yours to keep or leave", "Export or delete the account from Account."],
            ].map(([title, body]) => (
              <div key={title}>
                <h2 className="text-lg">{title}</h2>
                <p className="mt-2 text-sm text-muted-foreground">{body}</p>
              </div>
            ))}
          </Reveal>
        </section>

        <section className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
          <Reveal>
            <h2 className="font-serif text-4xl tracking-[-0.04em]">
              A closet full of clothes, and nothing to wear.
            </h2>
            <p className="mt-5 max-w-2xl text-muted-foreground">
              FitCheck is for people who repeat the same outfits, buy pieces they
              cannot style, and want a clearer way to use what they already own.
            </p>
          </Reveal>
        </section>

        <section id="how-it-works" className="border-y border-border bg-card">
          <div className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
            <Reveal>
              <h2 className="font-serif text-4xl tracking-[-0.04em]">How it works</h2>
            </Reveal>
            <ol className="mt-10 grid gap-6 md:grid-cols-3">
              {[
                ["Create your account", "Confirm your email, then open your account and save a few preferences."],
                ["Upload your clothes", "Add photos of pieces you already wear. You do not need the whole closet first."],
                ["Dress with a plan", "Generate or build outfits, then save the ones you want to wear again."],
              ].map(([title, body], index) => (
                <Reveal key={title} delayMs={index * 80}>
                  <li className="lift h-full rounded-2xl border border-border bg-background p-6">
                    <p className="text-sm text-muted-foreground">0{index + 1}</p>
                    <h3 className="mt-3 text-xl">{title}</h3>
                    <p className="mt-3 text-muted-foreground">{body}</p>
                  </li>
                </Reveal>
              ))}
            </ol>
          </div>
        </section>

        <section id="features" className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
          <Reveal>
            <h2 className="font-serif text-4xl tracking-[-0.04em]">Features</h2>
          </Reveal>
          <div className="mt-10 grid gap-6 md:grid-cols-2">
            {features.map((feature, index) => (
              <Reveal key={feature.title} delayMs={index * 60}>
                <article className="lift h-full rounded-2xl border border-border bg-card p-6">
                  <h3 className="text-xl">{feature.title}</h3>
                  <p className="mt-3 text-muted-foreground">{feature.body}</p>
                </article>
              </Reveal>
            ))}
          </div>
        </section>

        <section className="border-y border-border bg-card">
          <div className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
            <Reveal>
              <p className="text-xs tracking-[0.18em] text-muted-foreground uppercase">
                Demonstration
              </p>
              <h2 className="mt-3 font-serif text-4xl tracking-[-0.04em]">
                Outfit example
              </h2>
              <div className="mt-8 grid gap-4 md:grid-cols-3">
                {["Ivory shirt", "Black jeans", "White sneakers"].map((item) => (
                  <div key={item} className="rounded-2xl border border-border bg-background px-4 py-12">
                    {item}
                  </div>
                ))}
              </div>
              <p className="mt-4 text-sm text-muted-foreground">
                Demonstration outfit made from labeled sample garments. Not a live
                recommendation.
              </p>
            </Reveal>
          </div>
        </section>

        <section id="waitlist" className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
          <Reveal className="grid gap-10 lg:grid-cols-[1fr_0.9fr] lg:items-start">
            <div>
              <h2 className="font-serif text-4xl tracking-[-0.04em]">
                Start with an account
              </h2>
              <p className="mt-4 max-w-xl text-muted-foreground">
                Create an account to open your wardrobe, or leave an email if you
                only want a note later. The two are separate.
              </p>
              <Button asChild className="mt-6">
                <Link href={account ? "/app/settings" : "/register"}>
                  {account ? "Open your account" : "Create your account"}
                </Link>
              </Button>
            </div>
            <div className="rounded-2xl border border-border bg-card p-6">
              <h3 className="font-serif text-3xl">Get early access</h3>
              <p className="mt-3 text-muted-foreground">
                Leave an email for the waitlist. FitCheck stores it in the waitlist
                database.
              </p>
              <WaitlistForm apiOrigin={apiOrigin} />
            </div>
          </Reveal>
        </section>

        <section id="faq" className="border-t border-border bg-card">
          <div className="mx-auto max-w-6xl px-6 py-16 sm:px-10">
            <Reveal>
              <h2 className="font-serif text-4xl tracking-[-0.04em]">FAQ</h2>
              <p className="mt-4 max-w-2xl text-muted-foreground">
                Straight answers about accounts, photos, weather, and leaving.
              </p>
              <FaqList items={faqs} />
            </Reveal>
          </div>
        </section>
      </main>
      <SiteFooter />
    </div>
  );
}
