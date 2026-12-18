-- ============================================================================
-- Trainer Log, Exercise Library 1.2.7: strictly monotonic workout revisions and a closed acknowledgement path
-- ============================================================================
-- WHY   Review of 1.2.6 found, and the 1.2.7 sandbox reproduced on the unmodified 1.2.6 database:
--   (1) guard_logs() stamps updated_at with now(), the time the saving TRANSACTION STARTED. A client save whose transaction
--       started before a coach acknowledgement but reached the row after it gets updated_at < imported_at and is hidden.
--   (2) A coach session can UPDATE workout_logs.imported_at (and updated_at) directly through the table API, skipping the
--       revision check in mark_log_imported entirely.
-- WHAT IT CHANGES (additive or minimally invasive; no row data is changed except the two new columns)
--   a. workout_logs gets two NEW columns: rev (revision number, starts at 1, +1 on every client write) and imported_rev
--      (the revision the coach acknowledged). Existing rows: rev=1. imported_rev stays NULL for rows that are simply waiting,
--      and is set to 0 ("acknowledged before 1.2.7, NOT verified") for every row that looks acknowledged. A pre-1.2.7
--      acknowledgement cannot prove the coach saw that revision (race, legacy function, direct updates), so the 1.2.7 app
--      re-checks every 0 row against what the device actually holds (docs/SQL_MIGRATION_1.2.7.md, "Reconciliation").
--   b. guard_logs() is REPLACED by the same rules plus: rev is maintained by the server only; updated_at is now strictly
--      increasing for each row and always later than imported_at (greatest of clock_timestamp(), previous updated_at + 1us,
--      imported_at + 1us), so it no longer depends on transaction start time or on the clock never stepping back;
--      a coach may change imported_at / imported_rev ONLY through the acknowledgement functions (direct UPDATE is refused).
--   c. NEW function mark_log_imported_rev(client, log, seen_rev): compare-and-set on the integer revision. Used by 1.2.7.
--   d. mark_log_imported(client, log, seen_updated_at) (1.2.6) is REPLACED with identical behaviour, plus it sets imported_rev
--      and passes the new guard. The legacy mark_log_imported(client, log) is RETIRED: signed-in users can no longer call it
--      (it cannot check the revision). Its body is replaced so that, if it is ever re-enabled, its acknowledgements are recorded
--      as unverified (imported_rev 0). The previous permission is saved and restored by the rollback.
--   e. NEW private tables tl_schema_backup (exact previous function definitions and permission lists, for rollback) and tl_ack_calls
--      (which acknowledgement each trainer account used, and when: 'seen_updated_at' = 1.2.5/1.2.6, 'rev' = 1.2.7,
--      'legacy' only if it is ever re-enabled), with its private helper tl_ack_note().
--      Row level security on, no grants: not reachable through the app's API.
-- SAFE TO RE-RUN  yes. The first run's backup of the previous definitions is never overwritten.
-- ROLLBACK       lib127_rollback.sql (restores the saved definitions, drops the new function, columns and tables).
-- REQUIRES       phase0 + phase3 (+ phase4 if installed) and lib126_mark_log_imported_revision_safe.sql.
-- Run in the STAGING project first. See docs/SQL_MIGRATION_1.2.7.md.
-- ============================================================================

-- e. private backup of the definitions this script replaces (first run only)
create table if not exists public.tl_schema_backup(name text primary key, def text not null, saved_at timestamptz not null default now());
alter table public.tl_schema_backup enable row level security;
revoke all on public.tl_schema_backup from public, anon, authenticated;
-- ...and the exact permission list of each of those functions ('DEFAULT' = never changed), so the rollback restores it exactly.
-- Saved only together with the definitions on the first run, never from a state this script already changed.
insert into public.tl_schema_backup(name,def)
  select 'acl:'||p.oid::regprocedure::text, coalesce(p.proacl::text,'DEFAULT') from pg_proc p join pg_namespace n on n.oid=p.pronamespace
  where n.nspname='public' and p.oid::regprocedure::text in
    ('guard_logs()','mark_log_imported(uuid,text)','mark_log_imported(uuid,text,timestamp with time zone)')
    and not exists (select 1 from public.tl_schema_backup where name='guard_logs()')
on conflict (name) do nothing;
insert into public.tl_schema_backup(name,def)
  select p.oid::regprocedure::text, pg_get_functiondef(p.oid) from pg_proc p join pg_namespace n on n.oid=p.pronamespace
  where n.nspname='public' and p.oid::regprocedure::text in
    ('guard_logs()','mark_log_imported(uuid,text)','mark_log_imported(uuid,text,timestamp with time zone)')
on conflict (name) do nothing;

-- which acknowledgement each trainer account still uses: 'legacy' = Library 1.2.4 or older app copy, 'seen_updated_at' = 1.2.5/1.2.6,
-- 'rev' = 1.2.7. Lets you confirm that no old cached app copy is still in use before retiring the legacy function.
create table if not exists public.tl_ack_calls(coach_id uuid not null, fn text not null, calls bigint not null default 0,
  first_call timestamptz not null default now(), last_call timestamptz not null default now(), primary key(coach_id,fn));
alter table public.tl_ack_calls enable row level security;
revoke all on public.tl_ack_calls from public, anon, authenticated;
create or replace function public.tl_ack_note(p_fn text) returns void language sql security definer set search_path=public as $$
  insert into public.tl_ack_calls(coach_id,fn,calls) values(auth.uid(),p_fn,1)
  on conflict (coach_id,fn) do update set calls=tl_ack_calls.calls+1, last_call=now() $$;
revoke all on function public.tl_ack_note(text) from public, anon, authenticated;

-- a. revision columns (constant default: no table rewrite)
alter table public.workout_logs add column if not exists rev bigint not null default 1;
alter table public.workout_logs add column if not exists imported_rev bigint;

-- b. field guard with server-owned, strictly increasing revisions
create or replace function public.guard_logs() returns trigger language plpgsql security definer set search_path=public as $$
begin
  if current_setting('app.moving',true)='1' then return new; end if;
  if tg_op='INSERT' then
    if new.status='finished' and new.finished_at is null then new.finished_at:=now(); end if;
    new.imported_at:=null; new.imported_rev:=null; new.rev:=1; new.updated_at:=clock_timestamp(); return new;
  end if;
  if public.is_coach_of(old.client_id) and not public.is_client_of(old.client_id) then
    -- the coach may only mark a log as imported, and only through mark_log_imported*; the client's submission is never edited
    if current_setting('app.ack',true) is distinct from '1' then
      raise exception 'coach may only mark logs as imported (use mark_log_imported)'; end if;
    if (new.client_id,new.id,new.prescription_key,new.prescription_version,new.log_date,new.status,new.data,new.source,new.finished_at)
       is distinct from (old.client_id,old.id,old.prescription_key,old.prescription_version,old.log_date,old.status,old.data,old.source,old.finished_at)
    then raise exception 'coach may only mark logs as imported'; end if;
    new.rev:=old.rev; new.updated_at:=old.updated_at; return new;
  end if;
  if (new.client_id,new.id,new.prescription_key,new.prescription_version,new.source) is distinct from
     (old.client_id,old.id,old.prescription_key,old.prescription_version,old.source) then
    raise exception 'prescription link cannot be changed'; end if;
  new.imported_at:=old.imported_at;
  -- a new client revision of a row acknowledged before 1.2.7 (0 = unverified) is simply a new, unacknowledged revision
  new.imported_rev:=case when old.imported_rev=0 then null else old.imported_rev end;
  if new.status='finished' and old.status<>'finished' then new.finished_at:=now(); else new.finished_at:=old.finished_at; end if;
  new.rev:=old.rev+1;
  new.updated_at:=greatest(clock_timestamp(), old.updated_at+interval '1 microsecond',
                           coalesce(old.imported_at,'-infinity'::timestamptz)+interval '1 microsecond');
  return new;
end $$;
revoke all on function public.guard_logs() from public, anon, authenticated;

-- a (cont.) rows that look acknowledged were acknowledged by an older, unverifiable path: mark them 0 = "re-check" (the trigger is
--   bypassed for this one update; no other column changes). Rows already marked by an earlier run of this script are not touched.
do $$ begin
  perform set_config('app.moving','1',true);
  update public.workout_logs set imported_rev=0
    where imported_rev is null and imported_at is not null and updated_at<=imported_at;
  perform set_config('app.moving','',true);
end $$;

-- c. 1.2.7 acknowledgement: integer compare-and-set
create or replace function public.mark_log_imported_rev(p_client_id uuid, p_log_id text, p_seen_rev bigint)
returns boolean language plpgsql security definer set search_path=public as $$
declare n int;
begin
  if auth.uid() is null or not public.is_coach_of(p_client_id) then raise exception 'not allowed'; end if;
  if p_seen_rev is null then raise exception 'seen revision required'; end if;
  perform public.tl_ack_note('rev');
  perform set_config('app.ack','1',true);
  update public.workout_logs set imported_rev=rev, imported_at=greatest(now(),updated_at)
    where client_id=p_client_id and id=p_log_id and status='finished' and rev=p_seen_rev;
  get diagnostics n = row_count;
  perform set_config('app.ack','',true);
  if n=1 then return true; end if;
  if not exists (select 1 from public.workout_logs where client_id=p_client_id and id=p_log_id and status='finished') then
    raise exception 'log not found or not finished'; end if;
  return false;   -- a different revision is current: nothing was marked, it will be offered again
end $$;
revoke all on function public.mark_log_imported_rev(uuid,text,bigint) from public, anon;
grant execute on function public.mark_log_imported_rev(uuid,text,bigint) to authenticated;

-- d. 1.2.6 acknowledgement, same behaviour (compare-and-set on updated_at, which is now strictly increasing per row)
create or replace function public.mark_log_imported(p_client_id uuid, p_log_id text, p_seen_updated_at timestamptz)
returns boolean language plpgsql security definer set search_path=public as $$
declare n int;
begin
  if auth.uid() is null or not public.is_coach_of(p_client_id) then raise exception 'not allowed'; end if;
  if p_seen_updated_at is null then raise exception 'seen revision required'; end if;
  perform public.tl_ack_note('seen_updated_at');
  perform set_config('app.ack','1',true);
  update public.workout_logs set imported_rev=rev, imported_at=greatest(now(),updated_at)
    where client_id=p_client_id and id=p_log_id and status='finished' and updated_at=p_seen_updated_at;
  get diagnostics n = row_count;
  perform set_config('app.ack','',true);
  if n=1 then return true; end if;
  if not exists (select 1 from public.workout_logs where client_id=p_client_id and id=p_log_id and status='finished') then
    raise exception 'log not found or not finished'; end if;
  return false;
end $$;
revoke all on function public.mark_log_imported(uuid,text,timestamptz) from public, anon;
grant execute on function public.mark_log_imported(uuid,text,timestamptz) to authenticated;

-- d. legacy acknowledgement (Library 1.2.4 and older app copies) is RETIRED at release.
--    Save whether signed-in users could call it, so the rollback can restore exactly that (first run only).
insert into public.tl_schema_backup(name,def)
  select 'grant:mark_log_imported(uuid,text)', case when has_function_privilege('authenticated','public.mark_log_imported(uuid,text)','execute') then 'granted' else 'revoked' end
  where to_regprocedure('public.mark_log_imported(uuid,text)') is not null
on conflict (name) do nothing;
create or replace function public.mark_log_imported(p_client_id uuid, p_log_id text)
returns void language plpgsql security definer set search_path=public as $$
begin
  if auth.uid() is null or not public.is_coach_of(p_client_id) then raise exception 'not allowed'; end if;
  perform public.tl_ack_note('legacy');
  perform set_config('app.ack','1',true);
  -- cannot check the revision: recorded as acknowledged but UNVERIFIED (0), so a 1.2.7 device re-checks it
  update public.workout_logs set imported_rev=0, imported_at=greatest(now(),updated_at)
    where client_id=p_client_id and id=p_log_id and status='finished';
  if not found then perform set_config('app.ack','',true); raise exception 'log not found or not finished'; end if;
  perform set_config('app.ack','',true);
end $$;
revoke all on function public.mark_log_imported(uuid,text) from public, anon, authenticated;

notify pgrst, 'reload schema';
