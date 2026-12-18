-- Rollback for lib127_revision_guard.sql. Restores the exact function definitions AND permission lists saved by its first run,
-- removes the new function, the two new columns and the two private tables. Workout data is untouched
-- (updated_at values written while 1.2.7 was installed stay as they are; they are valid timestamps).
-- After this the 1.2.7 coach app falls back to the 1.2.6 acknowledgement automatically.
do $$ declare r record; g record; it record; fn regprocedure; restored int:=0; begin
  if not exists (select 1 from pg_tables where schemaname='public' and tablename='tl_schema_backup') then
    raise exception 'lib127 backup table not found: nothing to roll back'; end if;
  for r in select def from public.tl_schema_backup
           where name in ('guard_logs()','mark_log_imported(uuid,text)','mark_log_imported(uuid,text,timestamp with time zone)') loop
    execute r.def; end loop;
  -- every affected function's permission list exactly as it was before 1.2.7: remove all current grants, then grant the saved list
  for r in select substr(name,5) as sig, def from public.tl_schema_backup where name like 'acl:%' loop
    fn:=to_regprocedure('public.'||r.sig);
    if fn is null then continue; end if;
    for g in select distinct x.grantee from pg_proc p, aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) x where p.oid=fn loop
      execute format('revoke all on function %s from %s', fn, case when g.grantee=0 then 'public' else quote_ident(pg_get_userbyid(g.grantee)) end);
    end loop;
    for it in select * from aclexplode(case when r.def='DEFAULT' then acldefault('f',(select proowner from pg_proc where oid=fn)) else r.def::aclitem[] end) loop
      execute format('grant %s on function %s to %s%s', it.privilege_type, fn,
        case when it.grantee=0 then 'public' else quote_ident(pg_get_userbyid(it.grantee)) end, case when it.is_grantable then ' with grant option' else '' end);
    end loop;
    restored:=restored+1;
  end loop;
  -- installs made before permission lists were saved: only the legacy function's permission was recorded
  if restored=0 and exists (select 1 from public.tl_schema_backup where name='grant:mark_log_imported(uuid,text)' and def='granted') then
    execute 'grant execute on function public.mark_log_imported(uuid,text) to authenticated'; end if;
end $$;
drop function if exists public.mark_log_imported_rev(uuid,text,bigint);
alter table public.workout_logs drop column if exists imported_rev;
alter table public.workout_logs drop column if exists rev;
drop function if exists public.tl_ack_note(text);
drop table if exists public.tl_ack_calls;
drop table if exists public.tl_schema_backup;
notify pgrst, 'reload schema';
