-- Phase 3 identity, preferences, and remaining MVP tables.
-- Apply on Supabase Postgres. These statements need auth.users and storage.

create or replace function public.set_updated_at()
returns trigger
language plpgsql
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

create table if not exists public.profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  display_name text,
  city text,
  onboarding_completed_at timestamptz,
  onboarding_skipped_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint profiles_display_name_length check (
    display_name is null or char_length(display_name) between 1 and 80
  ),
  constraint profiles_city_length check (
    city is null or char_length(city) between 1 and 120
  )
);

create table if not exists public.style_preferences (
  user_id uuid primary key references public.profiles (id) on delete cascade,
  aesthetics text[] not null default '{}',
  favorite_colors text[] not null default '{}',
  preferred_fits text[] not null default '{}',
  typical_occasions text[] not null default '{}',
  styling_goals text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint style_preferences_aesthetics_allowed check (
    aesthetics <@ array[
      'streetwear',
      'minimalist',
      'casual',
      'smart_casual',
      'classic',
      'vintage',
      'formal',
      'athletic',
      'preppy'
    ]::text[]
  ),
  constraint style_preferences_fits_allowed check (
    preferred_fits <@ array['slim', 'regular', 'relaxed', 'oversized']::text[]
  ),
  constraint style_preferences_occasions_allowed check (
    typical_occasions <@ array[
      'everyday',
      'work',
      'evening',
      'formal',
      'athletic',
      'travel'
    ]::text[]
  ),
  constraint style_preferences_colors_length check (
    coalesce(cardinality(favorite_colors), 0) <= 12
  ),
  constraint style_preferences_goals_length check (
    styling_goals is null or char_length(styling_goals) between 1 and 280
  )
);

create table if not exists public.wardrobe_items (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles (id) on delete cascade,
  name text,
  category text,
  subcategory text,
  primary_color text,
  secondary_colors text[] not null default '{}',
  pattern text,
  material text,
  style text,
  seasons text[] not null default '{}',
  formality text,
  favorite boolean not null default false,
  image_path text not null,
  classification_status text not null default 'pending',
  classification_suggestions jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint wardrobe_items_name_length check (
    name is null or char_length(name) between 1 and 120
  ),
  constraint wardrobe_items_category_allowed check (
    category is null or category in (
      'tops',
      'bottoms',
      'outerwear',
      'shoes',
      'accessories',
      'dresses',
      'one_piece'
    )
  ),
  constraint wardrobe_items_formality_allowed check (
    formality is null or formality in (
      'casual',
      'smart_casual',
      'business',
      'formal',
      'athletic'
    )
  ),
  constraint wardrobe_items_status_allowed check (
    classification_status in ('pending', 'ready', 'failed', 'manual')
  ),
  constraint wardrobe_items_image_path check (
    image_path like (user_id::text || '/%')
  )
);

create table if not exists public.outfits (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles (id) on delete cascade,
  name text,
  source text not null,
  favorite boolean not null default false,
  occasion text,
  explanation text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint outfits_name_length check (
    name is null or char_length(name) between 1 and 120
  ),
  constraint outfits_source_allowed check (
    source in ('generated', 'manual', 'fallback')
  )
);

create table if not exists public.outfit_items (
  outfit_id uuid not null references public.outfits (id) on delete cascade,
  wardrobe_item_id uuid not null references public.wardrobe_items (id) on delete cascade,
  position integer not null default 0,
  primary key (outfit_id, wardrobe_item_id),
  constraint outfit_items_position_nonnegative check (position >= 0)
);

create table if not exists public.outfit_feedback (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles (id) on delete cascade,
  outfit_id uuid not null references public.outfits (id) on delete cascade,
  liked boolean,
  rating integer,
  note text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint outfit_feedback_one_per_user unique (user_id, outfit_id),
  constraint outfit_feedback_rating_range check (
    rating is null or rating between 1 and 5
  ),
  constraint outfit_feedback_note_length check (
    note is null or char_length(note) between 1 and 500
  )
);

create table if not exists public.ai_usage (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles (id) on delete cascade,
  operation text not null,
  model text,
  input_tokens integer,
  output_tokens integer,
  latency_ms integer,
  status text not null,
  created_at timestamptz not null default now(),
  constraint ai_usage_operation_allowed check (
    operation in ('classify', 'generate')
  ),
  constraint ai_usage_status_allowed check (
    status in ('ok', 'error', 'timeout', 'invalid')
  ),
  constraint ai_usage_tokens_nonnegative check (
    (input_tokens is null or input_tokens >= 0)
    and (output_tokens is null or output_tokens >= 0)
    and (latency_ms is null or latency_ms >= 0)
  )
);

create index if not exists wardrobe_items_user_id_idx on public.wardrobe_items (user_id);
create index if not exists wardrobe_items_user_category_idx on public.wardrobe_items (user_id, category);
create index if not exists outfits_user_id_idx on public.outfits (user_id);
create index if not exists outfit_feedback_user_id_idx on public.outfit_feedback (user_id);
create index if not exists ai_usage_user_created_idx on public.ai_usage (user_id, created_at desc);

create trigger profiles_set_updated_at
before update on public.profiles
for each row execute function public.set_updated_at();

create trigger style_preferences_set_updated_at
before update on public.style_preferences
for each row execute function public.set_updated_at();

create trigger wardrobe_items_set_updated_at
before update on public.wardrobe_items
for each row execute function public.set_updated_at();

create trigger outfits_set_updated_at
before update on public.outfits
for each row execute function public.set_updated_at();

create trigger outfit_feedback_set_updated_at
before update on public.outfit_feedback
for each row execute function public.set_updated_at();

create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  insert into public.profiles (id) values (new.id)
  on conflict (id) do nothing;
  insert into public.style_preferences (user_id) values (new.id)
  on conflict (user_id) do nothing;
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
after insert on auth.users
for each row execute function public.handle_new_user();

alter table public.profiles enable row level security;
alter table public.profiles force row level security;
alter table public.style_preferences enable row level security;
alter table public.style_preferences force row level security;
alter table public.wardrobe_items enable row level security;
alter table public.wardrobe_items force row level security;
alter table public.outfits enable row level security;
alter table public.outfits force row level security;
alter table public.outfit_items enable row level security;
alter table public.outfit_items force row level security;
alter table public.outfit_feedback enable row level security;
alter table public.outfit_feedback force row level security;
alter table public.ai_usage enable row level security;
alter table public.ai_usage force row level security;

revoke all on table public.profiles from public, anon, authenticated;
revoke all on table public.style_preferences from public, anon, authenticated;
revoke all on table public.wardrobe_items from public, anon, authenticated;
revoke all on table public.outfits from public, anon, authenticated;
revoke all on table public.outfit_items from public, anon, authenticated;
revoke all on table public.outfit_feedback from public, anon, authenticated;
revoke all on table public.ai_usage from public, anon, authenticated;

grant select, insert, update, delete on table public.profiles to authenticated;
grant select, insert, update, delete on table public.style_preferences to authenticated;
grant select, insert, update, delete on table public.wardrobe_items to authenticated;
grant select, insert, update, delete on table public.outfits to authenticated;
grant select, insert, update, delete on table public.outfit_items to authenticated;
grant select, insert, update, delete on table public.outfit_feedback to authenticated;
grant select, insert on table public.ai_usage to authenticated;

create policy profiles_own on public.profiles
  for all to authenticated
  using (id = auth.uid())
  with check (id = auth.uid());

create policy style_preferences_own on public.style_preferences
  for all to authenticated
  using (user_id = auth.uid())
  with check (user_id = auth.uid());

create policy wardrobe_items_own on public.wardrobe_items
  for all to authenticated
  using (user_id = auth.uid())
  with check (user_id = auth.uid());

create policy outfits_own on public.outfits
  for all to authenticated
  using (user_id = auth.uid())
  with check (user_id = auth.uid());

create policy outfit_items_own on public.outfit_items
  for all to authenticated
  using (
    exists (
      select 1 from public.outfits
      where outfits.id = outfit_items.outfit_id
        and outfits.user_id = auth.uid()
    )
  )
  with check (
    exists (
      select 1 from public.outfits
      where outfits.id = outfit_items.outfit_id
        and outfits.user_id = auth.uid()
    )
    and exists (
      select 1 from public.wardrobe_items
      where wardrobe_items.id = outfit_items.wardrobe_item_id
        and wardrobe_items.user_id = auth.uid()
    )
  );

create policy outfit_feedback_own on public.outfit_feedback
  for all to authenticated
  using (user_id = auth.uid())
  with check (
    user_id = auth.uid()
    and exists (
      select 1 from public.outfits
      where outfits.id = outfit_feedback.outfit_id
        and outfits.user_id = auth.uid()
    )
  );

create policy ai_usage_own_select on public.ai_usage
  for select to authenticated
  using (user_id = auth.uid());

create policy ai_usage_own_insert on public.ai_usage
  for insert to authenticated
  with check (user_id = auth.uid());

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
  'wardrobe',
  'wardrobe',
  false,
  10485760,
  array['image/jpeg', 'image/png', 'image/webp']
)
on conflict (id) do update
set
  public = excluded.public,
  file_size_limit = excluded.file_size_limit,
  allowed_mime_types = excluded.allowed_mime_types;

create policy wardrobe_objects_select_own
on storage.objects
for select to authenticated
using (
  bucket_id = 'wardrobe'
  and (storage.foldername(name))[1] = auth.uid()::text
);

create policy wardrobe_objects_insert_own
on storage.objects
for insert to authenticated
with check (
  bucket_id = 'wardrobe'
  and (storage.foldername(name))[1] = auth.uid()::text
);

create policy wardrobe_objects_update_own
on storage.objects
for update to authenticated
using (
  bucket_id = 'wardrobe'
  and (storage.foldername(name))[1] = auth.uid()::text
)
with check (
  bucket_id = 'wardrobe'
  and (storage.foldername(name))[1] = auth.uid()::text
);

create policy wardrobe_objects_delete_own
on storage.objects
for delete to authenticated
using (
  bucket_id = 'wardrobe'
  and (storage.foldername(name))[1] = auth.uid()::text
);
