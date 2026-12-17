-- Phase 5: automatic sync. Clients' workouts, body weight and goals reach the coach without a send step.
-- Safe to run more than once. Run in the Supabase SQL Editor (new query, paste, Run).

-- Shared profile data (body weight, weekly goal, set targets, goal text). The client writes it, the coach reads it.
create table if not exists public.client_state(
  client_id uuid primary key references public.client_links(id) on delete cascade,
  data jsonb not null check (pg_column_size(data)<500000),
  updated_at timestamptz not null default now());
alter table public.client_state enable row level security;
revoke all on public.client_state from anon, authenticated, public;
grant select,insert,update on public.client_state to authenticated;
drop policy if exists p_cs_client_sel on public.client_state;
drop policy if exists p_cs_client_ins on public.client_state;
drop policy if exists p_cs_client_upd on public.client_state;
drop policy if exists p_cs_coach_sel on public.client_state;
create policy p_cs_client_sel on public.client_state for select to authenticated using (public.is_client_of(client_id));
create policy p_cs_client_ins on public.client_state for insert to authenticated with check (public.is_client_of(client_id));
create policy p_cs_client_upd on public.client_state for update to authenticated using (public.is_client_of(client_id)) with check (public.is_client_of(client_id));
create policy p_cs_coach_sel on public.client_state for select to authenticated using (public.is_coach_of(client_id));
create or replace function public.guard_cs() returns trigger language plpgsql security definer set search_path=public as $$
begin new.updated_at:=now(); return new; end $$;
drop trigger if exists t_guard_cs on public.client_state;
create trigger t_guard_cs before insert or update on public.client_state for each row execute function public.guard_cs();

-- Clients can now fix their own past workouts at any time (the 48 hour limit is gone).
drop policy if exists p_logs_client_upd on public.workout_logs;
create policy p_logs_client_upd on public.workout_logs for update to authenticated
  using (public.is_client_of(client_id)) with check (public.is_client_of(client_id));
