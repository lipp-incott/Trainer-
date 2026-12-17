-- Rollback for lib127_revision_guard.sql. Restores the exact function definitions saved by its first run,
-- removes the new function, the two new columns and the two private tables. Workout data is untouched
-- (updated_at values written while 1.2.7 was installed stay as they are; they are valid timestamps).
-- After this the 1.2.7 coach app falls back to the 1.2.6 acknowledgement automatically.
do $$ declare r record; begin
  if not exists (select 1 from pg_tables where schemaname='public' and tablename='tl_schema_backup') then
    raise exception 'lib127 backup table not found: nothing to roll back'; end if;
  for r in select def from public.tl_schema_backup
           where name in ('guard_logs()','mark_log_imported(uuid,text)','mark_log_imported(uuid,text,timestamp with time zone)') loop
    execute r.def; end loop;
  -- the legacy function's permission as it was before 1.2.7
  if exists (select 1 from public.tl_schema_backup where name='grant:mark_log_imported(uuid,text)' and def='granted') then
    execute 'grant execute on function public.mark_log_imported(uuid,text) to authenticated'; end if;
end $$;
drop function if exists public.mark_log_imported_rev(uuid,text,bigint);
alter table public.workout_logs drop column if exists imported_rev;
alter table public.workout_logs drop column if exists rev;
drop function if exists public.tl_ack_note(text);
drop table if exists public.tl_ack_calls;
drop table if exists public.tl_schema_backup;
notify pgrst, 'reload schema';
