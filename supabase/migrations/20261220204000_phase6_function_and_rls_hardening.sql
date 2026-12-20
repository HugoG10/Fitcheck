-- Phase 6 hardening after the hosted schema was applied.
-- Keep signup profile creation working, and stop exposing trigger helpers over the API.

alter function public.set_updated_at() set search_path = public;

revoke all on function public.handle_new_user() from public;
revoke all on function public.handle_new_user() from anon;
revoke all on function public.handle_new_user() from authenticated;

do $$
begin
  if exists (select 1 from pg_roles where rolname = 'supabase_auth_admin') then
    grant execute on function public.handle_new_user() to supabase_auth_admin;
  end if;
end
$$;

drop policy if exists profiles_own on public.profiles;
create policy profiles_own on public.profiles
  for all to authenticated
  using (id = (select auth.uid()))
  with check (id = (select auth.uid()));

drop policy if exists style_preferences_own on public.style_preferences;
create policy style_preferences_own on public.style_preferences
  for all to authenticated
  using (user_id = (select auth.uid()))
  with check (user_id = (select auth.uid()));

drop policy if exists wardrobe_items_own on public.wardrobe_items;
create policy wardrobe_items_own on public.wardrobe_items
  for all to authenticated
  using (user_id = (select auth.uid()))
  with check (user_id = (select auth.uid()));

drop policy if exists outfits_own on public.outfits;
create policy outfits_own on public.outfits
  for all to authenticated
  using (user_id = (select auth.uid()))
  with check (user_id = (select auth.uid()));

drop policy if exists outfit_items_own on public.outfit_items;
create policy outfit_items_own on public.outfit_items
  for all to authenticated
  using (
    exists (
      select 1 from public.outfits
      where outfits.id = outfit_items.outfit_id
        and outfits.user_id = (select auth.uid())
    )
  )
  with check (
    exists (
      select 1 from public.outfits
      where outfits.id = outfit_items.outfit_id
        and outfits.user_id = (select auth.uid())
    )
    and exists (
      select 1 from public.wardrobe_items
      where wardrobe_items.id = outfit_items.wardrobe_item_id
        and wardrobe_items.user_id = (select auth.uid())
    )
  );

drop policy if exists outfit_feedback_own on public.outfit_feedback;
create policy outfit_feedback_own on public.outfit_feedback
  for all to authenticated
  using (user_id = (select auth.uid()))
  with check (
    user_id = (select auth.uid())
    and exists (
      select 1 from public.outfits
      where outfits.id = outfit_feedback.outfit_id
        and outfits.user_id = (select auth.uid())
    )
  );

drop policy if exists ai_usage_own_select on public.ai_usage;
create policy ai_usage_own_select on public.ai_usage
  for select to authenticated
  using (user_id = (select auth.uid()));

drop policy if exists ai_usage_own_insert on public.ai_usage;
create policy ai_usage_own_insert on public.ai_usage
  for insert to authenticated
  with check (user_id = (select auth.uid()));

drop policy if exists wardrobe_objects_select_own on storage.objects;
create policy wardrobe_objects_select_own
on storage.objects
for select to authenticated
using (
  bucket_id = 'wardrobe'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

drop policy if exists wardrobe_objects_insert_own on storage.objects;
create policy wardrobe_objects_insert_own
on storage.objects
for insert to authenticated
with check (
  bucket_id = 'wardrobe'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

drop policy if exists wardrobe_objects_update_own on storage.objects;
create policy wardrobe_objects_update_own
on storage.objects
for update to authenticated
using (
  bucket_id = 'wardrobe'
  and (storage.foldername(name))[1] = (select auth.uid())::text
)
with check (
  bucket_id = 'wardrobe'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

drop policy if exists wardrobe_objects_delete_own on storage.objects;
create policy wardrobe_objects_delete_own
on storage.objects
for delete to authenticated
using (
  bucket_id = 'wardrobe'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

create index if not exists outfit_feedback_outfit_id_idx
  on public.outfit_feedback (outfit_id);

create index if not exists outfit_items_wardrobe_item_id_idx
  on public.outfit_items (wardrobe_item_id);
