# FitCheck roadmap

Status: architecture approved. Phases 1 through 5 are complete. Phase 6 is in progress. Later phases have not started. Host configuration for Vercel and Railway is in the repository. The Open-Meteo free APIs cover a non-commercial beta with attribution. A hosted Supabase project exists and has the repository migrations. Vercel, Railway, production SMTP, and beta recruiting still need Hugo's accounts and secrets.

Work stops at the end of each phase for verification. Deferred MVP cuts stay deferred unless Hugo restores them: TanStack Query, Motion, background removal, Stripe, Resend, and lookbook collections.

---

## Phase 1 — Project foundation

**Status: complete.**

Done after approval:

- Initialize Next.js, TypeScript strict mode, Tailwind CSS, and shadcn/ui.
- Establish design tokens from the brief palette.
- Initialize FastAPI with validated settings.
- Implement `GET /health`.
- Add `.env.example` files, README, lint, typecheck, Pytest, and GitHub Actions.
- Copy approved Cursor rules into `.cursor/rules/`.
- Keep `ROADMAP.md` and `ARCHITECTURE.md` aligned with the approved design.
- Keep FastAPI OpenAPI as the backend contract. Hand-write the frontend health client against that schema.

Out of scope: landing page, auth, database, AI, analytics, waitlist, deployment.

---

## Phase 2 — Marketing website

**Status: complete.**

- Build the responsive landing page and visual identity.
- Use clearly labeled demonstration data. Do not fabricate testimonials, reviews, user counts, or partnerships.
- Implement waitlist registration: validation, duplicate prevention, consent, abuse prevention, secure storage.
- **The Phase 2 waitlist requires a database at that time.** Apply the `waitlist` migration and RLS. Local development may use Postgres. Production should use Supabase. Do not store emails in the frontend, memory, or a spreadsheet. Auth screens can still wait for Phase 3.
- Configure SEO metadata and social sharing tags.
- Add PostHog for landing and waitlist events, plus UTM capture. Keep autocapture from collecting form contents.
- Use CSS for subtle motion unless Motion is restored.
- Use Supabase only as needed for waitlist storage.

Out of scope: Resend, unless custom waitlist email is approved. Stripe. Product analytics beyond marketing events.

---

## Phase 3 — Authentication and database

**Status: complete.**

- Finish the Supabase project if Phase 2 created it only for waitlist, or create it if Phase 2 did not.
- Add versioned migrations for remaining MVP tables: `profiles`, `style_preferences`, `wardrobe_items`, `outfits`, `outfit_items`, `outfit_feedback`, `ai_usage`.
- Enable Row Level Security and ownership policies.
- Create the private `wardrobe` storage bucket and storage policies.
- Implement email registration, login, verification, password reset, persistent sessions, logout, and account deletion.
- **Production Auth email needs a configured SMTP provider before external users receive verification or password-reset mail.** Built-in Supabase Auth mail is for local and team testing only.
- Protect `/onboarding` and `/app/*` with server-side session checks.
- Build short onboarding: required aesthetics, optional questions, skip allowed.
- Implement profile and style preferences.

Out of scope: Google and Apple sign-in. Collections tables, unless restored. Billing.

---

## Phase 4 — Digital wardrobe

**Status: complete.**

- Build the authenticated app layout and navigation: Home, Wardrobe, AI Stylist, Lookbook, Settings.
- Implement image upload: file picker, drag-and-drop, multiple files, mobile capture, preview, compression, progress, retry.
- Store originals in the private bucket. Serve them with short-lived signed URLs.
- Implement wardrobe CRUD, search, and filters for category, color, style, and season.
- Classify clothing with the multimodal model. Store metadata. Treat uncertain fields as suggestions. Allow full manual edits.
- Record classification calls in `ai_usage` and enforce rate limits.

Out of scope: background removal and TanStack Query, unless restored.

---

## Phase 5 — AI personal stylist

**Status: complete.**

- Implement deterministic compatibility rules and wardrobe filters.
- Generate up to three outfits from clothes the user owns.
- Validate structured model output, clothing IDs, ownership, and outfit completeness.
- Return a limitation message when the wardrobe cannot support a complete outfit.
- Provide a deterministic fallback when the model is unavailable or returns invalid output.
- Render outfit results with real clothing images, explanation, occasion, advice, weather suitability, save, regenerate, like, and dislike.
- Compose collages in the UI from uploaded images. Do not generate fictional garments.
- Save, favorite, rename, rate, and delete outfits. Allow manual outfit creation.
- Integrate Open-Meteo using a user-entered city. Keep the app usable without location permission.
- Show today's recommendation, weather when available, and wardrobe empty states on `/app`.
- Keep FastAPI OpenAPI as the source of truth for new endpoints. Update the hand-written frontend client to match.

Out of scope: lookbook collections, unless restored. Personalization that retrains on feedback beyond storing likes, dislikes, and ratings.

---

## Phase 6 — Testing and beta launch

**Status: in progress.** Repository checks, export, tests, host configuration, and the Open-Meteo beta license check can land before hosted beta. The hosted Supabase project can be created and migrated from this environment. Creating the Vercel and Railway projects, confirming SMTP, recruiting testers, and monitoring cost still need hosting and mail setup.

- Tighten onboarding from beta observation.
- Audit auth, RLS, storage, CORS, rate limits, and deletion.
- Add data export.
- Add automated tests for auth boundaries, wardrobe ownership, classification validation, and outfit ID validation.
- Optimize image loading and core page performance.
- Deploy frontend to Vercel and backend to Railway.
- Confirm production SMTP is configured before inviting external testers who must receive Auth email.
- Recruit beta testers and collect feedback.
- Monitor OpenAI usage, storage growth, and host costs.
- Confirm Open-Meteo licensing for the beta's actual use. The free APIs cover a non-commercial beta with attribution. A commercial launch needs a paid plan.

---

## Phase 7 — Public launch

- Resolve beta feedback that blocks the core loop.
- Improve retention on the existing product, without adding the brief's future-feature list.
- Finalize production configuration and commercial weather access if FitCheck is operating as a business.
- Prepare privacy policy and terms for legal review, including third-party AI processing of clothing images.
- Launch marketing campaigns.
- Release FitCheck publicly.

---

## After MVP validation

Do not start these until the core loop is validated:

- Native mobile applications
- Virtual try-on
- Social profiles, outfit sharing, communities
- Marketplace, shopping recommendations, affiliate commerce
- Premium subscriptions and Stripe
- Vacation packing assistant
- Outfit calendar
- Background removal, collections, Resend, Motion, TanStack Query, Google/Apple sign-in, if they were deferred

---

## MVP acceptance criteria

The initial product is complete when a user can:

1. Discover FitCheck through the landing page.
2. Create an account.
3. Complete optional style onboarding.
4. Upload clothing images.
5. Automatically classify clothing.
6. Manage their digital wardrobe.
7. Generate personalized outfits using their existing clothes.
8. Save and rate outfit recommendations.
9. Return later and access their saved data.
10. Use the application comfortably on desktop and mobile browsers.
