-- ==========================================================================
-- FWIS — DEVELOPMENT-ONLY seed. NEVER apply this file to a production project.
-- ==========================================================================
-- Apply AFTER schema.sql, and only to a development/test Supabase project
-- with no real users or data. It recreates the demo self-enrolment helper
-- that the live test (verify/live-test.mjs) and local demos use:
--
--   select public.dev_join_demo_properties();
--
-- which makes the CALLER a duty-engineer of the two demo properties. That
-- is a privilege escalation by design, which is why it is not in schema.sql
-- (removed there 2026-12-05, FBPOIS-GAP-0001 P2 / Issue #11). Re-applying
-- schema.sql drops it again.
--
-- To undo on a development project:  drop function if exists public.dev_join_demo_properties();
-- ==========================================================================

create or replace function public.dev_join_demo_properties()
returns void
language sql
security definer
set search_path = public
as $$
  insert into public.property_members (user_id, property_id, role_id)
  select auth.uid(), p.property_id, 'duty-engineer'
  from (values ('prop-riverside'), ('prop-harbour')) as p(property_id)
  where auth.uid() is not null
  on conflict (user_id, property_id) do nothing;
$$;

-- Signed-in users only: never anonymous callers, and not PUBLIC by default.
revoke all on function public.dev_join_demo_properties() from public;
revoke all on function public.dev_join_demo_properties() from anon;
grant execute on function public.dev_join_demo_properties() to authenticated;
