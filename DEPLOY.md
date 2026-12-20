# FitCheck hosted beta deploy

This repository can be hosted. The services themselves are not created by these files. Deploy only after Hugo has Vercel, Railway, and Supabase accounts, and after production SMTP is configured.

Do not invite external testers until verification and password-reset mail arrive from the production SMTP sender.

## What to host

| Piece | Host | Config in this repo |
| --- | --- | --- |
| Next.js | Vercel | `frontend/vercel.json`. Set the Vercel Root Directory to `frontend`. |
| FastAPI | Railway | `backend/Dockerfile`. Set the Railway root directory to `backend`. Health check path `/health`. |
| Auth, Postgres, Storage | Supabase | Apply `supabase/migrations/` to the hosted project. |

Keep the service role key, database URL, JWT secret, and OpenAI key on Railway only.

## 1. Hosted Supabase

1. Create a Supabase project.
2. Apply every file in `supabase/migrations/` in filename order.
3. Confirm the private `wardrobe` bucket and its policies exist. The hosted FitCheck project already has these migrations. Do not put the project keys in git.
4. Set the Auth site URL to the Vercel origin.
5. Add these exact redirect URLs:
   - `https://<vercel-host>/auth/callback`
   - `https://<vercel-host>/reset-password`
6. Keep email confirmations enabled.

**Production Auth email needs a configured SMTP provider before FitCheck sends verification or password-reset mail to external users.** Built-in Supabase Auth mail is for local and team testing only. Configure custom SMTP in the Supabase Auth settings. Send a verification message and a password-reset message to a mailbox you control, and confirm both arrive, before inviting anyone else.

## 2. Railway API

Create a Railway service from this repository.

- Root directory: `backend`
- Builder: Dockerfile (`backend/Dockerfile`)
- Health check: `/health`

Set these variables. Leave a blank value only when the comment says the feature can stay off.

| Variable | Production value |
| --- | --- |
| `APP_ENV` | `production` |
| `CORS_ORIGINS` | JSON array with the exact Vercel origin, no trailing slash |
| `DATABASE_URL` | Supabase Postgres connection string |
| `SUPABASE_URL` | Supabase project origin |
| `SUPABASE_ANON_KEY` | Supabase anon key |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role key |
| `SUPABASE_JWT_SECRET` | Needed when Auth still signs tokens with HS256 |
| `OPENAI_API_KEY` | Optional. Classification stays off and outfit generation uses wardrobe rules when this is empty. |
| `OPENAI_MODEL` | `gpt-6-luna` |
| `WAITLIST_RATE_LIMIT_PER_IP_PER_HOUR` | `5` |
| `CLASSIFY_RATE_LIMIT_PER_USER_PER_DAY` | `20` |
| `GENERATE_RATE_LIMIT_PER_USER_PER_DAY` | `20` |

Railway sets `PORT`. The container listens on that port.

Confirm:

```bash
curl -sS https://<railway-host>/health
```

Expected body: `{"status":"ok"}`.

## 3. Vercel frontend

Create a Vercel project from this repository.

- Root Directory: `frontend`
- Framework: Next.js
- Install and build commands come from `frontend/vercel.json`

Set these variables before the production build. `NEXT_PUBLIC_*` values are baked in at build time.

| Variable | Production value |
| --- | --- |
| `NEXT_PUBLIC_APP_URL` | Vercel origin |
| `NEXT_PUBLIC_API_URL` | Railway API origin |
| `NEXT_PUBLIC_SUPABASE_URL` | Same Supabase origin as the API |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase anon key |
| `NEXT_PUBLIC_POSTHOG_KEY` | Leave blank to keep analytics off |
| `NEXT_PUBLIC_POSTHOG_HOST` | `https://us.i.posthog.com` |

After the first Vercel URL exists, update Railway `CORS_ORIGINS` and the Supabase Auth URLs if they were placeholders.

## 4. Smoke check

1. Open the Vercel site. Landing and waitlist should load.
2. Register with a mailbox you control. Confirm the SMTP message arrives.
3. Sign in, finish or skip onboarding, upload one clothing photo, and open the wardrobe.
4. Generate an outfit. Without `OPENAI_API_KEY`, the result should use the wardrobe rules.
5. Export account data from Settings.
6. Delete the test account and confirm the wardrobe photo is gone.

## Weather license

Open-Meteo's free forecast and geocoding APIs are for non-commercial use. The free limits are 10,000 calls per day, 5,000 per hour, and 600 per minute. Open-Meteo allows free-API beta testing.

A FitCheck beta with no subscriptions, ads, or paid features can use the free APIs. Keep the in-app credit next to the forecast: `Weather data by Open-Meteo.com`, a CC BY 4.0 link, GeoNames credit for city lookup, and a note that FitCheck shortens the forecast into a condition label.

Switch to Open-Meteo's commercial customer API, or another provider, before FitCheck operates as a commercial product. The paid plan must cover both geocoding and forecast calls. Railway can hit the free IP limits sooner than a dedicated server. The API already caches a successful reading for 30 minutes.

## Still required from Hugo

- Vercel and Railway projects
- Production secrets, entered in those dashboards and never committed
- Hosted Supabase Auth URLs, after the Vercel origin exists
- SMTP sender that delivers Auth mail
- Beta testers, after the smoke check and SMTP confirmation
