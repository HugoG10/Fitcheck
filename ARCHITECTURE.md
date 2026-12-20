# FitCheck architecture

Approved architecture for FitCheck. Hugo approved all eight decisions in the architecture review. This document is the repository record of that design.

Phase 6 adds account export, security checks, automated tests, host configuration for Vercel and Railway, and the Open-Meteo beta license check. The hosted Supabase project exists. Vercel, Railway, and beta recruiting have not started. Later sections describe the approved design for phases that have not started.

---

## Purpose

FitCheck helps people dress better with clothes they already own. The web app stores a private digital wardrobe, classifies garments, and recommends outfits using only items that belong to the signed-in user.

---

## Phase 6 now

What exists in this repository:

| Piece | Phase 6 state |
| --- | --- |
| `frontend/` | Marketing site, auth, onboarding, wardrobe, stylist, lookbook, settings, and data export. |
| `backend/` | Health, waitlist, profile, wardrobe, outfits, weather, account export, and account deletion. |
| Data | Waitlist and MVP tables with RLS. Wardrobe originals live in the private `wardrobe` bucket. |
| Contract | FastAPI OpenAPI at `/openapi.json` and `/docs` is the backend contract. Frontend clients are hand-written against that schema. |
| Auth | Supabase email/password. Wardrobe and stylist APIs require a verified email. Export and deletion require a signed-in user. |
| Classification | OpenAI `gpt-6-luna` behind a provider interface. Missing `OPENAI_API_KEY` fails clearly. Uncertain fields stay suggestions. |
| Outfit generation and weather | Generation uses owned wardrobe metadata. Invalid or unavailable model output falls back to wardrobe rules. Weather comes from Open-Meteo and a saved city. |
| Analytics | PostHog stays off unless `NEXT_PUBLIC_POSTHOG_KEY` is set. Autocapture is off. |

Local development:

1. Copy `frontend/.env.example` and `backend/.env.example`.
2. Start local Supabase, apply migrations, and set the ignored env files from `supabase status`.
3. Optionally set `OPENAI_API_KEY` for classification.
4. Run FastAPI and Next.js, verify an account, upload clothing, and generate outfits from `/app/stylist`.

Exact commands are in `README.md`.

**Production Auth email needs a configured SMTP provider before FitCheck sends verification or password-reset mail to external users.**

---

## System boundaries

```text
Browser
  ├─ Next.js
  │    ├─ Marketing pages, auth screens, authenticated UI
  │    ├─ Supabase Auth session (email/password)
  │    └─ Calls FastAPI with the user's access token
  │
  └─ Direct upload to Supabase Storage only if a signed upload URL is issued
       (default path: upload through FastAPI so type/size checks stay in one place)

FastAPI
  ├─ Validates Supabase JWT on every authenticated route
  ├─ Reads/writes Postgres with the user JWT so RLS still applies
  ├─ Uses the service role only for waitlist insert and account deletion
  ├─ Validates and stores clothing images in a private bucket
  ├─ Calls OpenAI for classification and outfit generation
  ├─ Validates clothing IDs and ownership before returning outfits
  └─ Calls Open-Meteo for weather

Supabase
  ├─ Auth
  ├─ Postgres + RLS
  └─ Private Storage bucket for wardrobe images

External
  ├─ OpenAI (server-side only)
  ├─ Open-Meteo (server-side only)
  └─ PostHog (Phase 2+, browser events with no wardrobe payloads)
```

| Component | Responsibility |
| --- | --- |
| Next.js | Marketing site, auth UI, onboarding, authenticated screens, design system. Holds no AI or service-role secrets. |
| FastAPI | Application API, authorization, validation, image checks, classification, recommendations, weather, waitlist writes, account deletion. |
| Supabase Auth | Identity, email verification, password reset, session tokens. |
| Supabase Postgres | Profiles, preferences, wardrobe metadata, outfits, feedback, waitlist, AI usage. |
| Supabase Storage | Original clothing images in a private bucket. |
| OpenAI | Untrusted model proposals. Never a source of authorization. |
| Open-Meteo | Current weather for a city. |
| PostHog | Funnel events. No wardrobe payloads. |

The backend stays independent of the Next.js UI so a later native client can call the same REST API. Native apps are out of MVP scope.

---

## Frontend

- Next.js App Router, React, strict TypeScript.
- Tailwind CSS and shadcn/ui, restyled to FitCheck tokens.
- React Hook Form and Zod for forms, starting when those forms exist.
- Route groups: marketing, auth, onboarding, authenticated app, added in the phases that need them.
- Server components load authenticated page data through FastAPI using the current session token.
- Client components handle upload progress, classification pending states, and outfit generation.
- TanStack Query and Motion stay out unless Hugo restores them.

Suggested routes:

Public: `/`, `/login`, `/register`, `/forgot-password`, `/privacy`, `/terms`

Authenticated: `/onboarding`, `/app`, `/app/wardrobe`, `/app/wardrobe/[id]`, `/app/stylist`, `/app/lookbook`, `/app/settings`

---

## Backend

FastAPI remains the only application API. Phase 1 uses `core/` for settings and CORS, and `main.py` for the app factory. Later phases add:

- `api/` — HTTP routes and status codes
- `core/` — auth, errors, rate limits
- `schemas/` — Pydantic request and response models
- `repositories/` — database access
- `services/ai/` — provider abstraction, timeouts, retries
- `services/recommendations/` — filters, compatibility rules, validation, fallback
- `services/images/` — type/size checks, storage paths
- `services/weather/` — geocoding and forecast

**OpenAPI generated by FastAPI is the backend contract.** The frontend uses a hand-written typed client. Do not generate a client from OpenAPI unless Hugo approves codegen. When an endpoint exists, the client types and review must match the OpenAPI schema.

Proposed later endpoints:

```text
GET    /health

GET    /api/v1/profile
PATCH  /api/v1/profile

GET    /api/v1/wardrobe
POST   /api/v1/wardrobe
GET    /api/v1/wardrobe/{id}
PATCH  /api/v1/wardrobe/{id}
DELETE /api/v1/wardrobe/{id}
POST   /api/v1/wardrobe/classify

POST   /api/v1/outfits/generate
GET    /api/v1/outfits
POST   /api/v1/outfits
GET    /api/v1/outfits/{id}
PATCH  /api/v1/outfits/{id}
DELETE /api/v1/outfits/{id}
POST   /api/v1/outfits/{id}/feedback

GET    /api/v1/weather
POST   /api/v1/waitlist
```

`PATCH /api/v1/outfits/{id}` covers rename and favorite. Collection endpoints are omitted while collections are deferred.

Errors use a consistent JSON shape: `code`, `message`, and optional `details`. List endpoints paginate.

CORS allows only the exact origins in `CORS_ORIGINS`. Wildcards and paths are rejected at startup.

---

## Authentication and authorization

These items start in Phase 3.

1. The user signs in with Supabase Auth (email and password).
2. Next.js stores the session in HTTP-only cookies through the Supabase SSR helpers.
3. Server-side Next.js checks redirect anonymous users away from `/onboarding` and `/app/*`.
4. Browser or server calls to FastAPI send `Authorization: Bearer <access_token>`.
5. FastAPI verifies the token signature, expiry, and audience.
6. FastAPI loads the user id from the token. It never trusts a user id from the request body.
7. Every wardrobe and outfit query includes that user id. RLS repeats the same check in Postgres.

Email verification is required before wardrobe and stylist APIs succeed.

Google and Apple sign-in can be enabled later in Supabase Auth without changing the FastAPI token check.

**Production Auth email needs a configured SMTP provider before FitCheck sends mail to external users.** Supabase Auth's built-in mail is enough for local and team testing. Verification and password-reset messages to real customers must not rely on the default built-in sender.

Account deletion is a backend operation: delete storage objects, delete owned rows, delete the Auth user.

---

## Data

MVP tables, created from Phase 3 unless a table is required earlier:

| Table | Role | When |
| --- | --- | --- |
| `waitlist` | Email, consent timestamp, UTM fields | **Phase 2. The waitlist requires a database at that time.** |
| `profiles` | Display name, city, onboarding completion, timestamps | Phase 3 |
| `style_preferences` | Aesthetics and optional preference fields | Phase 3 |
| `wardrobe_items` | Metadata, favorite flag, original image path, classification status | Phase 3 |
| `outfits` | Name, source (`generated` or `manual`), favorite, timestamps | Phase 3 |
| `outfit_items` | Outfit to wardrobe item membership | Phase 3 |
| `outfit_feedback` | Like, dislike, rating, optional note | Phase 3 |
| `ai_usage` | Per-call operation, model, tokens, latency, status | Phase 3 schema, used from Phase 4 |

Deferred: `outfit_collections`, `collection_outfits`.

Rules:

- UUID primary keys
- Foreign keys and `ON DELETE` behavior that matches account and item deletion
- Indexes on `user_id`, wardrobe filters, and outfit ownership
- Unique waitlist email
- Check constraints for enums such as category and formality
- `created_at` and `updated_at` on mutable tables
- RLS enabled on every table
- Migrations live in `supabase/migrations/`

Waitlist storage uses Postgres through FastAPI. Phase 3 Auth and profile tables use Supabase Postgres. Local development may use the Supabase CLI stack. Do not persist waitlist emails in memory, a spreadsheet, or the frontend.

If `DATABASE_URL` is missing, waitlist registration fails clearly with HTTP 503.

Image bytes are never stored in Postgres.

---

## Storage

- Private bucket: `wardrobe`
- Path: `{user_id}/{item_id}/original.{ext}`
- Allowed types: JPEG, PNG, WebP
- FastAPI checks content type and size before write
- Reads: FastAPI confirms ownership, then returns a short-lived signed URL
- Deletes: removing an item or an account removes the objects
- Processed cutout paths are added only if background removal is approved later

The anon key cannot list or read another user's folder. Storage policies key off the first path segment equaling `auth.uid()`.

---

## AI recommendation flow

Classification:

1. User uploads an image.
2. FastAPI stores the original and creates a `wardrobe_items` row with status `pending`.
3. `POST /api/v1/wardrobe/classify` sends the image to the model once.
4. Pydantic validates category, colors, pattern, material, style, season, and formality.
5. Uncertain fields are stored as suggestions. The user can edit every field.
6. Later reads use stored metadata. The image is not reclassified unless the user asks.

Outfit generation:

1. Load the caller's wardrobe and preferences.
2. Filter by occasion, weather, formality, season, and any pinned item IDs.
3. Apply compatibility rules.
4. If no complete outfit is possible, return `insufficient_wardrobe` and the missing categories.
5. Send candidate metadata and IDs to the model with a structured output schema.
6. Validate schema, ID existence, ownership, uniqueness, and completeness.
7. On timeout or invalid output, build a deterministic fallback outfit from the filtered set and mark `source=fallback`.
8. Return real item records and signed image URLs.
9. Persist an outfit only when the user saves it.

The model cannot execute SQL, choose another user's IDs that survive validation, or invent garments. Copy that mentions an item must match a returned wardrobe item.

Provider abstraction: `services/ai/` exposes classify and propose-outfits operations. The rest of the backend depends on that interface, not on a specific SDK call site.

Cost controls: one classification per upload, metadata-only generation when possible, timeouts, limited retries, per-user daily caps, and `ai_usage` rows.

---

## Weather

- FastAPI calls Open-Meteo. The browser does not call the weather API directly.
- The user enters a city. FastAPI geocodes it and stores the city on the profile.
- Browser geolocation runs only if the user chooses that action.
- Generation and the home page still work when weather is missing. The UI says weather is unavailable.
- Cache the latest successful conditions to survive a short provider outage.
- Display attribution required by Open-Meteo's data license: `Weather data by Open-Meteo.com` linked to https://open-meteo.com/, a CC BY 4.0 link, GeoNames credit for city lookup, and a note that FitCheck shortens the forecast into a condition label.
- Free Open-Meteo access is for non-commercial use, with limits of 10,000 calls per day, 5,000 per hour, and 600 per minute. Open-Meteo allows free-API beta testing. A non-commercial beta with no subscriptions, ads, or paid features can use the free forecast and geocoding APIs.
- Switch to the commercial customer API, or another provider, before FitCheck operates as a commercial product. That paid plan must cover both geocoding and forecast calls.
- Shared hosts such as Railway can hit the free IP limits sooner than a dedicated server. The 30-minute weather cache reduces repeat calls.

---

## Analytics

PostHog starts in Phase 2 and stays disabled until a project key is configured.

Phase 2 events: `landing_visited`, `waitlist_registered`. Later events include account created, onboarding completed, first clothing item uploaded, first outfit generated, outfit saved, recommendation liked or disliked, returning user.

Forbidden payloads: clothing images, signed URLs, wardrobe attributes, stylist prompts, email addresses, precise coordinates.

UTM parameters may be stored on the waitlist row and attached as campaign properties.

Phase 1 has no analytics SDK.

---

## Deployment

| Piece | Host |
| --- | --- |
| Next.js | Vercel |
| FastAPI | Railway |
| Auth, Postgres, Storage | Supabase |
| Source and CI | GitHub and GitHub Actions |

Phase 6 adds `frontend/vercel.json`, `backend/Dockerfile`, and [DEPLOY.md](DEPLOY.md). The hosted Supabase project holds the repository migrations. Creating the Vercel and Railway projects still needs those accounts. Production Auth email still needs SMTP before external testers are invited.

Environments: local, and production after beta. A staging Supabase project is useful before public launch and is not required for Phase 1.

CORS on FastAPI allows only the configured frontend origins.

CI on pull requests: frontend lint and typecheck, backend Pytest. Phase 1 CI also runs the frontend production build and backend lint and type checks.

---

## Security

- Server-side token validation on every authenticated FastAPI route
- Ownership checks in application code and RLS
- Private images and short-lived signed URLs
- Explicit CORS
- Pydantic and Zod validation
- Startup validation of required environment variables
- Image type and size limits
- Rate limits on waitlist, auth-adjacent endpoints, classify, and generate
- Service role key only on the backend
- No secrets in git
- No sensitive data in logs: no tokens, no image bytes, no full prompts if they contain personal detail
- Account and image deletion
- Minimal profile data

Treat user input, uploads, and model output as untrusted.

---

## Privacy

Clothing images are personal data. Classification sends those images to OpenAI. The privacy policy must disclose that processing. Outfit generation should prefer stored metadata over sending images again.

Users can edit classifications, delete items, export data in Phase 6, and delete the account.

Location is a city name unless the user opts into a one-time browser location read.

---

## Approved decisions

1. Keep a separate FastAPI backend as the only application API, with Next.js as the web client.
2. Defer TanStack Query, Motion, background removal, Stripe, Resend, and lookbook collections from the MVP.
3. Add PostHog in Phase 2, with no wardrobe, image, prompt, or precise-location data.
4. Keep a thin `ai_usage` table for rate limits and cost tracking.
5. Treat OpenAPI as the backend contract and hand-write the frontend API client until the API stabilizes.
6. Authorize FastAPI with the user's Supabase JWT and keep RLS in force; use the service role only for waitlist inserts and account deletion.
7. Ship weather from a user-entered city, request browser location only on explicit user action, and use Open-Meteo with a commercial license before public commercial launch.
8. Start Phase 1 only after architecture approval.
