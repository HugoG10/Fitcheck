create extension if not exists pgcrypto;

create table if not exists public.waitlist (
  id uuid primary key default gen_random_uuid(),
  email text not null,
  consent_at timestamptz not null,
  utm_source text,
  utm_medium text,
  utm_campaign text,
  utm_content text,
  utm_term text,
  created_at timestamptz not null default now(),
  constraint waitlist_email_unique unique (email),
  constraint waitlist_email_normalized check (email = lower(email)),
  constraint waitlist_email_length check (char_length(email) between 3 and 320)
);

alter table public.waitlist enable row level security;
-- Apply this migration as the backend database role so that role owns the table
-- and can insert while public roles remain blocked by RLS.

revoke all on table public.waitlist from public;

do $$
begin
  if exists (select 1 from pg_roles where rolname = 'anon') then
    revoke all on table public.waitlist from anon;
  end if;
  if exists (select 1 from pg_roles where rolname = 'authenticated') then
    revoke all on table public.waitlist from authenticated;
  end if;
end
$$;
