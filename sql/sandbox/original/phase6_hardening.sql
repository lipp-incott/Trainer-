-- Trainer Log — Phase 6: small security hardening. Safe to run more than once. Changes no data and no app behaviour.
-- Run in the Supabase SQL Editor (new query, paste, Run). Run audit_rls.sql first if you want a before/after picture.

-- The three helper functions used inside the security rules only need to be callable by signed-in users.
-- (They return false for everyone else, so this is tidying, not a leak fix.)
revoke all on function public.is_coach(), public.is_coach_of(uuid), public.is_client_of(uuid) from public, anon;
grant execute on function public.is_coach(), public.is_coach_of(uuid), public.is_client_of(uuid) to authenticated;

-- Trigger functions are run by the database itself and never need to be callable by anyone.
do $$ declare f text; begin
  for f in select p.oid::regprocedure::text from pg_proc p join pg_namespace n on n.oid=p.pronamespace
           where n.nspname='public' and p.proname in ('guard_logs','guard_checkins','guard_fb','guard_mw','guard_cs') loop
    execute format('revoke all on function %s from public, anon, authenticated', f);
  end loop; end $$;
