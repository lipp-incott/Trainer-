-- ============================================================================
-- Trainer Log, Exercise Library 1.2.6: revision-safe acknowledgement of client workouts
-- ============================================================================
-- WHAT IT DOES   Adds ONE new function, mark_log_imported(client, log, seen_updated_at).
--                It marks a client's finished workout as "received" only if that workout is still
--                the exact revision the coach app imported. If the client saved a newer revision in
--                the meantime it marks nothing and returns false, so the newer revision stays in
--                the coach's list. The check and the mark are one atomic UPDATE.
-- WHAT IT DOES NOT DO   No table, column, policy, trigger or existing function is changed or removed.
--                The old two-argument mark_log_imported(client, log) is left exactly as it is, so
--                older app builds keep working while you update.
-- SAFE TO RE-RUN  (create or replace; grants are idempotent).
-- ROLLBACK       sql/migrations/lib126_rollback.sql  (drops only this one function).
-- REQUIRES       phase0_client_app.sql and phase3_logs.sql already installed (public.is_coach_of, public.workout_logs).
-- Run it in the Supabase SQL editor of the STAGING project first (see docs/SQL_MIGRATION_1.2.6.md).
-- ============================================================================

create or replace function public.mark_log_imported(p_client_id uuid, p_log_id text, p_seen_updated_at timestamptz)
returns boolean language plpgsql security definer set search_path=public as $$
declare n int;
begin
  if auth.uid() is null or not public.is_coach_of(p_client_id) then raise exception 'not allowed'; end if;
  if p_seen_updated_at is null then raise exception 'seen revision required'; end if;
  -- atomic compare-and-set: only the revision the coach saw is acknowledged
  update public.workout_logs set imported_at = now()
    where client_id = p_client_id and id = p_log_id and status = 'finished'
      and updated_at = p_seen_updated_at;
  get diagnostics n = row_count;
  if n = 1 then return true; end if;
  if not exists (select 1 from public.workout_logs where client_id = p_client_id and id = p_log_id and status = 'finished') then
    raise exception 'log not found or not finished';
  end if;
  return false;   -- a newer revision exists: nothing was marked, it will be offered again
end $$;

revoke all on function public.mark_log_imported(uuid, text, timestamptz) from public, anon;
grant execute on function public.mark_log_imported(uuid, text, timestamptz) to authenticated;

-- make the API see the new function immediately
notify pgrst, 'reload schema';
