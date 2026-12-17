-- Trainer Log Client App — Phase 3: client workout logs
-- Run AFTER phase0_client_app.sql (phase2_publish.sql is separate and independent). Additive, safe to run again.
-- The client app saves logs straight into workout_logs (rules from phase 0 already protect them).
-- This adds one thing: marking a log as imported using the SERVER clock, so a later edit by the
-- client (within their 48-hour window) is reliably noticed and offered to you again.

create or replace function public.mark_log_imported(p_client_id uuid, p_log_id text)
returns void language plpgsql security definer set search_path=public as $$
begin
  if auth.uid() is null or not public.is_coach_of(p_client_id) then raise exception 'not allowed'; end if;
  update public.workout_logs set imported_at=now()
    where client_id=p_client_id and id=p_log_id and status='finished';
  if not found then raise exception 'log not found or not finished'; end if;
end $$;

revoke all on function public.mark_log_imported(uuid,text) from public, anon;
grant execute on function public.mark_log_imported(uuid,text) to authenticated;
